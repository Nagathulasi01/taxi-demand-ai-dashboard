<div align="center">
  <h1 align="center">🚕 Taxi Demand Operations AI System</h1>
  <h3>Real-Time Intelligent Urban Mobility Simulation Center</h3>
</div>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white"/>
  <img src="https://img.shields.io/badge/Plotly-%233F4F75.svg?style=for-the-badge&logo=plotly&logoColor=white"/>
</p>

## 📖 Concept 
This is a **Production-Grade AI Operations Dashboard** designed to predict, visualize, and simulate urban taxi/ride-hailing demand across major Indian metropolitan areas. Built with a bespoke cinematic UI, it acts as a simulated platform similar to backend operations interfaces used by major transit networks (Uber, Ola, Lyft). 

The system links directly to predictive machine-learning models mapped against live traffic density, meteorological variables, algorithmic time multipliers, and regional festival events.

---

## ⚡ Premium Features

*   **🎬 Cinematic Entry Sequence:** Full bespoke glassmorphism front-end UI. Bypasses standard Streamlit layers to render a fully floating `100vh` 3D-effect landing page driven by CSS keyframe animations.
*   **🏎️ High-Performance PyDeck Engine:** Instead of static visuals, the mapping utilizes multi-layer `PyDeck` rendering:
    *   **`TripsLayer`:** Simulates swarms of AI-pathfinding taxis looping through traffic grids based directly on live mathematical predictions.
    *   **`ColumnLayer`:** Generates elevated heatmap bounds ranking critical sectors structurally.
    *   **`ArcLayer`:** Draws dynamic convergence routes connecting secondary zones to primary demand hotspots.
*   **🧠 Explainable AI (WHY Panel):** Context-aware diagnostics that trace model weights explicitly (Weather, Peak hours, Festivities) and prints human-readable explanations regarding exactly *why* algorithms returned specific output demands.
*   **🎮 Scenario Simulator (What-If Engine):** Real-time interactive controls allowing platform operators to instantly simulate specific urban conditions (e.g., initiating a Monsoon + High Traffic layer) to watch backend physics instantly map adjustments across the city without server refreshing.
*   **🚨 Automatic Alert Tracking:** Evaluates arrays natively on every frame sequence to trigger glowing neon `SURGE` or `LOW DEMAND` bounds immediately when physical parameters cross critical operational thresholds.
*   **🎙️ Live TTS Voice Assistant:** Python hooks natively into Google's `gTTS` library to physically announce tactical insights regarding specific zone-surges via the browser's speakers dynamically.

---

## 🏗️ System Architecture

```text
taxi-demand-prediction/
│
├── data/                       # Contains synthetic Indian city dataset
├── models/                     # Saved Machine Learning weights/pipelines
│
├── 01_generate_dataset.py      # Simulator modeling telemetry/constraints
├── 02_train_models.py          # ML Engineering pipeline (Random Forest / XGBoost)
├── app.py                      # Main Cinematic Streamlit Operations Dashboard
└── README.md                   # Project documentation
```

---

## 🚀 Getting Started

### 1. Requirements & Installations
It is highly recommended to construct a standard virtual environment before pulling dependencies.
```bash
pip install pandas numpy scikit-learn xgboost streamlit pydeck plotly joblib gTTS
```

### 2. Prepare the Neural Weights
Execute the data generation and ML training pipelines to build your underlying prediction logic natively for your machine.
```bash
# Spin up synthetic datasets reflecting urban parameters
python 01_generate_dataset.py

# Train the primary intelligence models locally
python 02_train_models.py 
```

### 3. Launch Operations Console
Boot the Streamlit Command Center.
```bash
streamlit run app.py
```
*(The system will deploy securely to `http://localhost:8501`)*

---

## 🔬 Tech Stack
*   **Front-End:** Streamlit, Custom HTML/CSS Flexbox, PyDeck (WebGL mapping)
*   **Prediction Backend:** Scikit-Learn, Random Forests, Data Mappers.
*   **Audio Mapping:** `gTTS` (Google Text-to-Speech)
*   **Geospatial Tracking:** Plotly & Pydeck

---
<div align="center">
  <b>Built for Professional Portfolio & Advanced UI/UX Demonstrations</b>
</div>
