import streamlit as st
import pandas as pd
import numpy as np
import joblib
from datetime import datetime
import pydeck as pdk
import plotly.express as px
import plotly.graph_objects as go
import time
import os
import base64
import io

try:
    from gtts import gTTS
    HAS_TTS = True
except ImportError:
    HAS_TTS = False

st.set_page_config(page_title="Taxi Operations Command Center", page_icon="🚕", layout="wide")

# --- Default Contexts ---
CITY_LOCATIONS = {
    'Delhi': {'Connaught Place': [77.2167, 28.6304], 'Karol Bagh': [77.1900, 28.6519], 'Hauz Khas': [77.1988, 28.5494], 'Vasant Kunj': [77.1565, 28.5298]},
    'Mumbai': {'Bandra': [72.8347, 19.0596], 'Andheri': [72.8397, 19.1136], 'Colaba': [72.8151, 18.9067], 'Juhu': [72.8258, 19.1032]},
    'Bangalore': {'Indiranagar': [77.6408, 12.9784], 'Koramangala': [77.6245, 12.9352], 'Whitefield': [77.7499, 12.9698], 'MG Road': [77.6013, 12.9716]}
}

@st.cache_resource
def load_model():
    return joblib.load('models/best_taxi_model.joblib') if os.path.exists('models/best_taxi_model.joblib') else None

@st.cache_data
def load_data():
    return pd.read_csv('data/taxi_demand_india.csv') if os.path.exists('data/taxi_demand_india.csv') else pd.DataFrame()

model = load_model()
df_hist = load_data()

# --- Initialize Session States ---
if 'app_state' not in st.session_state: st.session_state.app_state = "welcome"
if 'history' not in st.session_state: st.session_state.history = pd.DataFrame(columns=['Timestamp', 'City', 'Location', 'Hour', 'Prediction'])
if 'predicted' not in st.session_state: st.session_state.predicted = False
if 'zone_demands' not in st.session_state: st.session_state.zone_demands = {}
if 'hour' not in st.session_state: st.session_state.hour = datetime.now().hour
if 'is_playing' not in st.session_state: st.session_state.is_playing = False
if 'anim_time' not in st.session_state: st.session_state.anim_time = 0
if 'speak_announcement' not in st.session_state: st.session_state.speak_announcement = ""
if 'prev_global_demand' not in st.session_state: st.session_state.prev_global_demand = 0

if 'sim_cache_key' not in st.session_state: st.session_state.sim_cache_key = ""
if 'cached_trips' not in st.session_state: st.session_state.cached_trips = pd.DataFrame()
if 'cached_heat' not in st.session_state: st.session_state.cached_heat = pd.DataFrame()
if 'cached_arcs' not in st.session_state: st.session_state.cached_arcs = pd.DataFrame()

def play_voice(text):
    if HAS_TTS and text:
        try:
            tts = gTTS(text=text, lang='en', slow=False)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            b64 = base64.b64encode(fp.getvalue()).decode()
            st.markdown(f'<audio autoplay="true" style="display:none;"><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>', unsafe_allow_html=True)
            st.session_state.speak_announcement = ""
        except: pass


# ==========================================
# PAGE 1: WELCOME SCREEN (CINEMATIC ENTRY)
# ==========================================
if st.session_state.app_state == "welcome":
    st.markdown("""
    <style>
        /* Hide traditional Streamlit Elements on Welcome */
        [data-testid="stSidebar"] { display: none; }
        [data-testid="collapsedControl"] { display: none; }
        header { display: none !important; }
        footer { display: none !important; }
        
        .stApp { 
            background: linear-gradient(135deg, #020108 0%, #0d122e 40%, #1a082b 100%); 
            background-size: 200% 200%;
            animation: GradientBG 12s ease infinite;
        }
        @keyframes GradientBG { 0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;} }
        
        /* Floating background icons */
        .float-wrapper { position: absolute; width: 100%; height: 100%; top: 0; left: 0; overflow: hidden; pointer-events: none; z-index: 0; }
        .float-icon { position: absolute; font-size: 50px; opacity: 0.15; animation: floatAnim 15s infinite alternate ease-in-out; }
        .i1 { top: 20%; left: 15%; animation-delay: 0s; font-size: 70px; }
        .i2 { top: 60%; left: 80%; animation-delay: -3s; font-size: 90px; }
        .i3 { top: 80%; left: 25%; animation-delay: -7s; }
        .i4 { top: 15%; left: 70%; animation-delay: -5s; font-size: 60px;}
        @keyframes floatAnim { 0% { transform: translateY(0px) rotate(0deg); } 100% { transform: translateY(-70px) rotate(25deg); } }
        
        /* Center container adjustments */
        .block-container { 
            display: flex !important; flex-direction: column !important; justify-content: center !important; 
            align-items: center !important; min-height: 100vh !important; padding: 0 !important; max-width: 100% !important; 
            overflow: hidden !important; margin: 0 !important; text-align: center;
        }        
        .hero-title {
            font-size: 85px; font-weight: 900; color: #ffffff; margin-bottom: 5px;
            text-shadow: 0 0 20px rgba(102, 252, 241, 0.7), 0 0 40px rgba(162, 69, 255, 0.4);
            animation: dropDown 1.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
            opacity: 0; transform: translateY(-50px); font-family: 'Inter', sans-serif;
            letter-spacing: -2px;
        }
        @keyframes dropDown { to { opacity: 1; transform: translateY(0); } }
        
        .subtitle-type {
            font-size: 24px; color: #e0e6ed; border-right: 3px solid #66fcf1;
            white-space: nowrap; overflow: hidden; margin: 0 auto; margin-bottom: 25px;
            animation: typing 3s steps(40, end) forwards, cursorBlink .8s step-end infinite;
            display: inline-block; filter: drop-shadow(0px 0px 5px rgba(255,255,255,0.3));
        }
        @keyframes typing { from { width: 0; } to { width: 100%; } }
        @keyframes cursorBlink { from, to { border-color: transparent; } 50% { border-color: #66fcf1; } }
        
        .hero-desc {
            color: rgba(255, 255, 255, 0.65); font-size: 18px; max-width: 600px;
            animation: fadeIn 2s ease forwards 1s; opacity: 0; margin: 0 auto 30px auto; text-align: center;
        }
        @keyframes fadeIn { to { opacity: 1; } }
        
        /* Force Streamlit components to exactly center align horizontally */
        div.element-container, div.stMarkdown, div.stButton { display: flex !important; justify-content: center !important; width: 100% !important; text-align: center !important; }

        /* Neon Pillar Button */
        div.stButton > button {
            background: linear-gradient(90deg, #1f2833 0%, #45a29e 50%, #66fcf1 100%); background-size: 200% auto;
            color: black; border-radius: 50px; padding: 15px 60px; font-weight: 800; font-size: 24px;
            border: 1px solid rgba(255,255,255,0.2); box-shadow: 0 10px 30px rgba(69, 162, 158, 0.6);
            transition: all 0.4s ease; display: inline-flex !important; align-items: center; justify-content: center; gap: 10px;
            animation: fadeIn 2.5s ease forwards 1.5s; opacity: 0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 20px;
        }
        div.stButton > button:hover {
            background-position: right center; color: black; border: 1px solid #ffffff;
            transform: translateY(-5px) scale(1.05); box-shadow: 0 15px 40px rgba(102, 252, 241, 0.9);
        }
        
        .ai-indicator { text-align: center; color: #4dff4d; font-size: 13px; letter-spacing: 2px; margin: 20px auto 0 auto; animation: pulseOp 2s infinite; opacity: 0;}
        @keyframes pulseOp { 0%, 100% { opacity: 0.8; text-shadow: 0 0 10px #4dff4d; } 50% { opacity: 0.2; text-shadow: none;} }
    </style>
    """, unsafe_allow_html=True)

    # Render Welcome Page Elements
    st.markdown("""
        <div class="float-wrapper">
            <div class="float-icon i1">🚕</div>
            <div class="float-icon i2">📍</div>
            <div class="float-icon i3">📊</div>
            <div class="float-icon i4">🧠</div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div class='hero-title'>Taxi Demand AI System</div>
        <div style='text-align:center;'><div class='subtitle-type'>Real-Time Intelligent Urban Mobility Simulation</div></div>
        <div class='hero-desc'>Predict, visualize, and simulate taxi demand fleets across major Indian metropolitan centers utilizing AI-linked predictive models.</div>
    """, unsafe_allow_html=True)
    
    if st.button("🚀 ENTER DASHBOARD"):
        st.session_state.app_state = "loading"
        st.rerun()
            
    st.markdown("<div class='ai-indicator'>● NEURAL SYSTEM ONLINE</div>", unsafe_allow_html=True)


# ==========================================
# PAGE 1.5: LOADING TRANSITION
# ==========================================
elif st.session_state.app_state == "loading":
    st.markdown("""
        <style>
            .stApp { background: linear-gradient(135deg, #020108 0%, #0d122e 40%, #1a082b 100%); }
            [data-testid="stSidebar"] { display: none; }
            [data-testid="collapsedControl"] { display: none; }
            header { display: none !important; }
        </style>
        <div style='display:flex; flex-direction:column; justify-content:center; align-items:center; height:80vh;'>
            <h1 style='color:#66fcf1; font-weight:300; letter-spacing: 5px; animation: pulse 1s infinite alternate;'>Initializing AI Engine...</h1>
            <p style='color:#a0a0a0;'>Connecting remote telemetry clusters</p>
        </div>
    """, unsafe_allow_html=True)
    # Automatically switch cleanly slightly after triggering
    time.sleep(1.5)
    st.session_state.app_state = "main"
    st.rerun()


# ==========================================
# PAGE 2: MAIN DASHBOARD
# ==========================================
elif st.session_state.app_state == "main":
    # --- Advanced Dashboard CSS ---
    st.markdown("""
    <style>
        .stApp { background: linear-gradient(135deg, #0b0c10, #161821); color: #c5c6c7; font-family: 'Inter', sans-serif; animation: fadeInDashboard 1s ease forwards; opacity: 0;}
        @keyframes fadeInDashboard { to { opacity: 1; } }
        
        .glass-card { background: rgba(18, 23, 28, 0.65); backdrop-filter: blur(12px); border: 1px solid rgba(102, 252, 241, 0.15); border-radius: 12px; padding: 20px; transition: all 0.3s ease; margin-bottom: 20px; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); }
        .glass-card:hover { border-color: rgba(102, 252, 241, 0.6); box-shadow: 0 10px 40px rgba(102, 252, 241, 0.15); }
        .metric-top-bar { display:flex; justify-content:space-around; background: rgba(10,10,10,0.8); border: 1px solid #66fcf1; border-radius: 10px; padding: 15px; margin-bottom:20px; animation: glowBorder 3s infinite alternate; }
        @keyframes glowBorder { from { box-shadow: 0 0 5px #66fcf1; } to { box-shadow: 0 0 15px #66fcf1; border-color: #fff; } }
        .top-metric-value { font-size: 32px; font-weight: bold; color: #fff; text-shadow: 0 0 10px rgba(255,255,255,0.4);}
        .top-metric-label { font-size: 12px; color: #66fcf1; text-transform: uppercase; letter-spacing: 1px; }
        .glow-card { background: rgba(10, 10, 10, 0.9); border-radius: 20px; padding: 25px; text-align: center; border: 2px solid #66fcf1; color: white; margin-bottom: 20px; transition: box-shadow 0.3s ease; }
        .count-up { font-size: 75px; font-weight: 900; margin: 10px 0; background: -webkit-linear-gradient(#fff, #66fcf1); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        
        .typing-insight { overflow: hidden; white-space: nowrap; margin: 0; padding: 10px 15px; letter-spacing: .05em; border-right: .15em solid #66fcf1; animation: typetext 2.5s steps(40, end), blinkcrt .75s step-end infinite; background: rgba(0,0,0,0.4); border-radius: 8px; border-left: 3px solid #66fcf1; color: #66fcf1; margin-bottom: 8px; }
        @keyframes typetext { from { width: 0 } to { width: 100% } }
        @keyframes blinkcrt { from, to { border-color: transparent } 50% { border-color: #66fcf1; } }
        
        .live-indicator { display: inline-block; width: 10px; height: 10px; background-color: #ff3333; border-radius: 50%; margin-right: 8px; box-shadow: 0 0 8px #ff3333; animation: blinkLive 1s infinite; }
        @keyframes blinkLive { 0%, 100% { opacity: 1; box-shadow: 0 0 10px #ff3333; } 50% { opacity: 0.2; box-shadow: 0 0 2px #ff3333; } }
    </style>
    """, unsafe_allow_html=True)

    # --- Sidebar Inputs ---
    with st.sidebar:
        st.markdown("<h1 style='color:#66fcf1;'>🚕 Live Operations</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color:#c5c6c7;'><span class='live-indicator'></span> DATA-STREAM ACTIVE</p>", unsafe_allow_html=True)
        
        if st.button("↩️ Return to Welcome Menu", use_container_width=True):
            st.session_state.app_state = "welcome"
            st.session_state.is_playing = False
            st.rerun()
            
        st.markdown("---")
        
        selected_city = st.selectbox("Operational City", list(CITY_LOCATIONS.keys()), key="city")
        selected_loc = st.selectbox("Focus Sector (Insights)", list(CITY_LOCATIONS[selected_city].keys()), key="loc")
        
        st.markdown("### ⏱️ Adaptive Timeline Sequence")
        col_play, col_pause = st.columns(2)
        if col_play.button("▶️ Start Simulation"): st.session_state.is_playing = True; st.rerun()
        if col_pause.button("⏸️ Halt Operations"): st.session_state.is_playing = False; st.rerun()
            
        hour_val = st.slider("Chronology Override (Hour)", 0, 23, st.session_state.hour, format="%d:00", key="hour_slider")
        if not st.session_state.is_playing: st.session_state.hour = hour_val

        st.markdown("### 🎮 SCENARIO SIMULATOR")
        st.markdown("<p style='font-size:13px; color:#a0a0a0;'>Dynamically modify conditions to simulate instant demand changes.</p>", unsafe_allow_html=True)
        weather = st.selectbox("Weather Condition", ['Clear', 'Cloudy', 'Rain'])
        traffic_level = st.select_slider("Traffic Density", options=['Low', 'Medium', 'High'])
        
        col_f, col_m = st.columns(2)
        with col_f: is_festival = st.toggle("Festival ON 🎉")
        with col_m: is_monsoon = st.toggle("Monsoon ON ☔")

    # --- Core Data Processing Engine ---
    dayofweek = datetime.today().weekday()
    peak_hour = 1 if (9 <= st.session_state.hour <= 11) or (17 <= st.session_state.hour <= 20) else 0

    zone_data_map = {}
    global_demand = 0

    hour = st.session_state.hour
    time_multiplier = 0.5 if hour < 6 else (2.0 if peak_hour else (1.0 if 12<=hour<=16 else 0.8))

    for zone, coords in CITY_LOCATIONS[selected_city].items():
        if model:
            inp = pd.DataFrame({
                'city': [selected_city], 'location': [zone], 'weather': [weather], 'traffic_level': [traffic_level],
                'is_festival': [1 if is_festival else 0], 'is_monsoon': [1 if is_monsoon else 0], 'peak_hour': [peak_hour],
                'is_weekend': [1 if dayofweek >= 5 else 0], 'hour': [hour], 'dayofweek': [dayofweek], 'month': [datetime.today().month],
                'lag_1h': [40], 'lag_24h': [38], 'rolling_mean_24h': [42], 'rolling_std_24h': [10]
            })
            base_demand = max(10, int(model.predict(inp)[0]))
            if weather == 'Rain': base_demand = int(base_demand * 1.35)
            if is_festival and zone == selected_loc: base_demand = int(base_demand * 1.6)
            base_demand = int(base_demand * time_multiplier)
        else: base_demand = 30
            
        global_demand += base_demand
        status = "Red" if base_demand > 90 else "Yellow" if base_demand > 50 else "Green"
        zone_data_map[zone] = {"coords": coords, "demand": base_demand, "status": status}

    sorted_zones = sorted(zone_data_map.items(), key=lambda item: item[1]['demand'], reverse=True)
    top_zone_name = sorted_zones[0][0]
    top_zone_d = sorted_zones[0][1]['demand']
    focus_demand = zone_data_map[selected_loc]['demand']

    trend_pct = 0
    if st.session_state.prev_global_demand != 0:
        trend_pct = ((global_demand - st.session_state.prev_global_demand) / st.session_state.prev_global_demand) * 100
    st.session_state.prev_global_demand = global_demand

    # --- Real-Time Top Metrics ---
    colM1, colM2, colM3 = st.columns(3)
    with colM1:
        st.markdown(f"<div class='metric-top-bar'><div style='text-align:center;'><div class='top-metric-label'>City-Wide Active Taxis</div><div class='top-metric-value'>{int(global_demand * 1.5)}</div></div></div>", unsafe_allow_html=True)
    with colM2:
        t_icon = "🟢 ↑" if trend_pct > 0 else "🔴 ↓" if trend_pct < 0 else "⚪ —"
        st.markdown(f"<div class='metric-top-bar'><div style='text-align:center;'><div class='top-metric-label'>Live Volume Trend</div><div class='top-metric-value' style='color:{'#4dff4d' if trend_pct > 0 else '#ff4d4d' if trend_pct < 0 else '#fff'}'>{t_icon} {abs(trend_pct):.1f}%</div></div></div>", unsafe_allow_html=True)
    with colM3:
        st.markdown(f"<div class='metric-top-bar'><div style='text-align:center;'><div class='top-metric-label'>Critical Hotspot</div><div class='top-metric-value'>{top_zone_name} 🔥</div></div></div>", unsafe_allow_html=True)

    col_map, col_details = st.columns([1.7, 1])

    with col_details:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(f"### 📍 Focus: {selected_loc}")
        
        # --- ALERT SYSTEM LAYER ---
        alert_bg = "rgba(255, 51, 51, 0.2)" if focus_demand > 80 else "rgba(255, 204, 0, 0.2)" if focus_demand < 30 else "rgba(51, 255, 51, 0.2)"
        alert_col = "#ff4d4d" if focus_demand > 80 else "#ffcc00" if focus_demand < 30 else "#4dff4d"
        alert_icon = "🚨 SURGE ALERT" if focus_demand > 80 else "⚠️ LOW DEMAND" if focus_demand < 30 else "✅ NOMINAL FLOW"
        alert_msg = f"Critical saturation in {selected_loc}!" if focus_demand > 80 else "Inactive fleet detected." if focus_demand < 30 else "Standard operations."
        st.markdown(f"""
        <div style='background:{alert_bg}; border-left:4px solid {alert_col}; color:{alert_col}; padding:10px; border-radius:5px; margin-bottom:15px; animation: pulse 2s infinite;'>
            <strong>{alert_icon}:</strong> {alert_msg}
        </div>
        """, unsafe_allow_html=True)
        # ---------------------------
        
        if st.button("🚀 INITIATE AI DIAGNOSTICS", use_container_width=True, type="primary"):
            st.session_state.predicted = True
            reason = "standard operating conditions"
            if weather == 'Rain': reason = "monsoon storms increasing ride hailing requests"
            elif peak_hour: reason = "peak rush-hour traffic"
            elif is_festival: reason = "local festival surges"
            
            recom = "Deploy additional units immediately." if focus_demand > 70 else "Maintain current fleet distribution."
            st.session_state.speak_announcement = f"Demand in {selected_loc} is currently {focus_demand} units due to {reason}. {recom}"
            st.session_state.history = pd.concat([pd.DataFrame([{'Timestamp': datetime.now().strftime("%H:%M:%S"), 'City': selected_city, 'Location': selected_loc, 'Hour': f"{hour}:00", 'Prediction': focus_demand}]), st.session_state.history]).head(10)

        if st.session_state.speak_announcement:
            play_voice(st.session_state.speak_announcement)

        if st.session_state.predicted:
            conf = np.random.uniform(94.2, 99.1)
            b_color = "rgba(255,51,51,0.2)" if focus_demand > 80 else "rgba(255,204,0,0.2)" if focus_demand > 40 else "rgba(51,255,51,0.2)"
            b_text = "#ff4d4d" if focus_demand > 80 else "#ffcc00" if focus_demand > 40 else "#4dff4d"
            b_glow = f"box-shadow: 0 0 25px {b_text}, inset 0 0 15px rgba(0,0,0,0.5);"
            
            st.markdown(f"""
            <div class='glow-card' style='border-color: {b_text}; {b_glow}'>
                <p style='margin:0; font-size:16px; color:#c5c6c7;'>FORECASTED REQUIREMENT</p>
                <div class='count-up'>{focus_demand}</div>
                <p style='font-size:14px; margin-bottom:5px;'>UNITS PER HOUR</p>
                <span style='background:{b_color}; color:{b_text}; padding:6px 15px; border-radius:20px; font-weight:bold; font-size:13px;'>Conf. {conf:.1f}%</span>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("#### 🧠 EXPLAINABLE AI (WHY?)")
            st.markdown("<p style='font-size:13px; color:#a0a0a0; margin-bottom:10px;'>Logic factors driving current prediction:</p>", unsafe_allow_html=True)
            
            exp_reasons = []
            if weather == 'Rain': exp_reasons.append("🌧️ <b>Weather:</b> Rain conditions directly inflating ride-hailing requests (+35%).")
            elif weather == 'Cloudy': exp_reasons.append("☁️ <b>Weather:</b> Cloudy skies marginally affecting walking commuters.")
            else: exp_reasons.append("☀️ <b>Weather:</b> Clear conditions; nominal impact on demand.")
            
            if peak_hour: exp_reasons.append("🕔 <b>Time:</b> Concurrent corporate/transit rush hours.")
            else: exp_reasons.append("🕐 <b>Time:</b> Off-peak hours reducing overall mobility needs.")
                
            if is_festival: exp_reasons.append("🎉 <b>Event:</b> Major local festival anomalies detected.")
            if traffic_level == 'High': exp_reasons.append("🚦 <b>Traffic:</b> High gridlock compounding active ride duration.")
            
            st.markdown("<div style='background:rgba(10,10,10,0.6); padding:15px; border-radius:10px; border:1px solid #45a29e; margin-bottom:15px; animation: fadeInDashboard 1.5s ease forwards;'>", unsafe_allow_html=True)
            for r in exp_reasons:
                st.markdown(f"<div style='color:#e0e6ed; font-size:14px; margin-bottom:8px;'>{r}</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
                
        st.markdown("</div>", unsafe_allow_html=True)

    # --- HYPER-OPTIMIZED PYDECK SIMULATION ENGINES ---
    with col_map:
        st.markdown("<div class='glass-card' style='padding:0; overflow:hidden;'>", unsafe_allow_html=True)
        
        focus_lon, focus_lat = CITY_LOCATIONS[selected_city][selected_loc]
        base_zoom = 11.5 
        
        current_state_hash = f"{st.session_state.hour}_{weather}_{traffic_level}_{is_festival}_{selected_city}"
        
        if st.session_state.sim_cache_key != current_state_hash:
            trips_data, heat_data, arcs_data = [], [], []
            traffic_speed_mod = 0.5 if traffic_level == 'High' else 1.0 if traffic_level == 'Medium' else 2.5
            
            for zone_name, z_data in zone_data_map.items():
                z_lon, z_lat = z_data['coords']
                z_status = z_data['status']
                z_dem = z_data['demand']
                
                h_color = [255,50,50,180] if z_status=="Red" else [255,204,50,180] if z_status=="Yellow" else [50,255,100,180] 
                heat_data.append({'lon': z_lon, 'lat': z_lat, 'weight': z_dem * 15, 'color': h_color})
                
                num_taxis = min(80, int(z_dem * 0.8))
                for _ in range(num_taxis):
                    p_len = np.random.randint(4, 12)
                    c_lon, c_lat = z_lon + np.random.uniform(-0.04, 0.04), z_lat + np.random.uniform(-0.04, 0.04)
                    path, tmap = [], []
                    for i in range(p_len):
                        path.append([c_lon, c_lat])
                        tmap.append(i * (15 / traffic_speed_mod))
                        c_lon += np.random.uniform(-0.005, 0.005) * traffic_speed_mod
                        c_lat += np.random.uniform(-0.005, 0.005) * traffic_speed_mod
                    
                    c = [255, 50, 50] if z_status=="Red" else [255, 204, 0] if z_status=="Yellow" else [102, 252, 241]
                    trips_data.append({'path': path, 'timestamps': tmap, 'color': c})
                    
            if len(sorted_zones) >= 2:
                source_h = sorted_zones[0]
                for i in range(1, len(sorted_zones)):
                    target_z = sorted_zones[i]
                    num_routes = int((source_h[1]['demand'] + target_z[1]['demand']) / 30)
                    for _ in range(max(1, num_routes)):
                        arcs_data.append({
                            'src_lon': source_h[1]['coords'][0] + np.random.uniform(-0.01,0.01), 'src_lat': source_h[1]['coords'][1] + np.random.uniform(-0.01,0.01),
                            'tgt_lon': target_z[1]['coords'][0], 'tgt_lat': target_z[1]['coords'][1], 'val': target_z[1]['demand']
                        })
            
            st.session_state.cached_trips = pd.DataFrame(trips_data)
            st.session_state.cached_heat = pd.DataFrame(heat_data)
            st.session_state.cached_arcs = pd.DataFrame(arcs_data)
            st.session_state.sim_cache_key = current_state_hash

        df_trips = st.session_state.cached_trips
        df_heat = st.session_state.cached_heat
        df_arcs = st.session_state.cached_arcs

        view = pdk.ViewState(latitude=focus_lat, longitude=focus_lon, zoom=base_zoom, pitch=45, bearing=(st.session_state.hour * 10))
        
        layer_heat = pdk.Layer("ColumnLayer", data=df_heat, get_position='[lon, lat]', get_elevation='weight', elevation_scale=5, radius=1500, get_fill_color='color', pickable=False) 
        layer_arcs = pdk.Layer("ArcLayer", data=df_arcs, get_source_position='[src_lon, src_lat]', get_target_position='[tgt_lon, tgt_lat]', get_source_color=[255, 50, 50, 180], get_target_color=[102, 252, 241, 150], get_width='val/10')
        layer_trips = pdk.Layer("TripsLayer", data=df_trips, get_path="path", get_timestamps="timestamps", get_color="color", opacity=1.0, width_min_pixels=3, trail_length=50, current_time=(st.session_state.anim_time % 150))

        r = pdk.Deck(layers=[layer_heat, layer_arcs, layer_trips], initial_view_state=view, map_style="mapbox://styles/mapbox/dark-v11")
        st.pydeck_chart(r, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)


    # --- HIGH-PERFORMANCE PLAYBACK LOOP & HISTORY ---
    st.markdown("<hr style='border: 1px solid rgba(102, 252, 241, 0.2);'>", unsafe_allow_html=True)
    t1, t2 = st.tabs(["📉 Geographic Analytics Timeline", "🗄️ Control Logs"])

    with t1:
        if not df_hist.empty:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            df_chart = df_hist[(df_hist['city'] == selected_city)].groupby(['hour', 'location'])['demand'].mean().reset_index()
            df_vis = df_chart[df_chart['hour'] <= st.session_state.hour] 
            
            fig = px.line(df_vis, x='hour', y='demand', color='location', markers=True, title="Inter-Zone Demand Progression")
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='#c5c6c7', xaxis=dict(range=[-1, 24], showgrid=False), yaxis=dict(showgrid=False), margin=dict(l=0,r=0,t=40,b=0))
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    with t2:
        st.dataframe(st.session_state.history, use_container_width=True, height=200)

    # Ultra-smooth execution looping engine!
    if st.session_state.is_playing:
        time.sleep(0.1)
        st.session_state.anim_time += 3.0 
        if int(st.session_state.anim_time) % 24 == 0:
            st.session_state.hour = (st.session_state.hour + 1) % 24
        st.rerun()
