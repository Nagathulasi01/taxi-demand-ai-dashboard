import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_indian_taxi_dataset(start_date='2023-01-01', end_date='2023-12-31', save_path='data/taxi_demand_india.csv'):
    """
    Generates a synthetic taxi demand dataset simulating multiple Indian cities (Delhi, Mumbai, Bangalore).
    """
    print("Generating synthetic dataset for Delhi, Mumbai, and Bangalore...")
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    date_rng = pd.date_range(start=start_date, end=end_date, freq='h')
    
    cities = {
        'Delhi': ['Connaught Place', 'Karol Bagh', 'Hauz Khas', 'Vasant Kunj'],
        'Mumbai': ['Bandra', 'Andheri', 'Colaba', 'Juhu'],
        'Bangalore': ['Indiranagar', 'Koramangala', 'Whitefield', 'MG Road']
    }
    
    data = []
    
    festivals = {
        '2023-01-26': 'Republic Day',
        '2023-03-08': 'Holi',
        '2023-08-15': 'Independence Day',
        '2023-10-24': 'Dussehra',
        '2023-11-12': 'Diwali',
        '2023-12-25': 'Christmas'
    }
    
    for city, locations in cities.items():
        for loc in locations:
            # We don't want to loop through every hour individually if it's too slow, but it's small enough (~35k hours total)
            df_loc = pd.DataFrame({'datetime': date_rng})
            df_loc['city'] = city
            df_loc['location'] = loc
            
            df_loc['hour'] = df_loc['datetime'].dt.hour
            df_loc['month'] = df_loc['datetime'].dt.month
            df_loc['dayofweek'] = df_loc['datetime'].dt.dayofweek
            
            # Base Demand
            np.random.seed(42) # for reproducibility
            base_demand = np.random.randint(20, 100, size=len(df_loc))
            
            # Peak Hour (office timings 9-11 AM, 5-8 PM)
            df_loc['peak_hour'] = df_loc['hour'].apply(lambda h: 1 if (9 <= h <= 11) or (17 <= h <= 20) else 0)
            
            # Weekend
            df_loc['is_weekend'] = df_loc['dayofweek'].apply(lambda d: 1 if d >= 5 else 0)
            
            # Festival
            df_loc['date_str'] = df_loc['datetime'].dt.strftime('%Y-%m-%d')
            df_loc['is_festival'] = df_loc['date_str'].apply(lambda d: 1 if d in festivals else 0)
            
            # Monsoon (June to Sept)
            df_loc['is_monsoon'] = df_loc['month'].apply(lambda m: 1 if 6 <= m <= 9 else 0)
            
            # Weather mapping based on monsoon
            def get_weather(is_monsoon):
                if is_monsoon:
                    return np.random.choice(['Rain', 'Cloudy', 'Clear'], p=[0.5, 0.3, 0.2])
                else:
                    return np.random.choice(['Clear', 'Cloudy', 'Rain'], p=[0.7, 0.2, 0.1])
            df_loc['weather'] = df_loc['is_monsoon'].apply(get_weather)
            
            # Traffic Level (1=Low, 2=Medium, 3=High) mapped to strings
            def get_traffic(peak, weekend):
                if peak == 1:
                    return np.random.choice(['High', 'Medium'], p=[0.7, 0.3])
                elif weekend == 1:
                    return np.random.choice(['Medium', 'High', 'Low'], p=[0.4, 0.4, 0.2])
                else:
                    return np.random.choice(['Low', 'Medium'], p=[0.6, 0.4])
            df_loc['traffic_level'] = df_loc.apply(lambda row: get_traffic(row['peak_hour'], row['is_weekend']), axis=1)
            
            # Demand Adjustments
            demand = base_demand.copy()
            
            mask_weather_rain = df_loc['weather'] == 'Rain'
            demand[mask_weather_rain] = demand[mask_weather_rain] * 1.4
            
            mask_peak = df_loc['peak_hour'] == 1
            demand[mask_peak] = demand[mask_peak] * 1.5
            
            mask_festival = df_loc['is_festival'] == 1
            demand[mask_festival] = demand[mask_festival] * 1.3
            
            # Apply some traffic dampening
            mask_traffic_high = df_loc['traffic_level'] == 'High'
            demand[mask_traffic_high] = demand[mask_traffic_high] * 0.9  # People might avoid cabs
            
            # Round and cap
            df_loc['demand'] = demand.astype(int)
            df_loc['demand'] = df_loc['demand'].apply(lambda x: max(10, x + np.random.randint(-5, 5)))
            
            df_loc.drop(columns=['date_str'], inplace=True)
            data.append(df_loc)
            
    df = pd.concat(data, ignore_index=True)
    df.to_csv(save_path, index=False)
    print(f"Dataset saved to {save_path}. Shape: {df.shape}")
    return df

if __name__ == "__main__":
    create_indian_taxi_dataset()
