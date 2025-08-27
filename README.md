# 🌳 Smart Deforestation Monitoring & Prediction System

> The Amazon is not only the lungs of our planet, it's also one of the most vital frontiers in the fight against climate change.

This repository contains an advanced monitoring and prediction system for deforestation in the Brazilian Legal Amazon. The system integrates satellite imagery, climate data, and machine learning to provide actionable insights into deforestation patterns and their environmental impacts.

The Amazon rainforest plays a fundamental role in global climate regulation, biodiversity conservation, and indigenous protection. Monitoring and mitigating its deforestation is not just a national concern—it's a global responsibility.

## 💡 Why This Project Matters

Deforestation in the Amazon is a complex phenomenon driven by multiple environmental and human factors.  
By integrating and analyzing large volumes of data, this project generates actionable insights for predicting and understanding forest loss.  
It aligns with the broader mission of applying data science for good—using advanced technology to support environmental sustainability.

## 🚀 Key Features

- **🌍 Interactive Region Mapping**
  - Visualize deforestation patterns across the Amazon
  - Explore protected areas and indigenous territories
  - Download regional statistics and maps

- **🌦️ Climate Impact Analysis**
  - Correlate climate variables with deforestation rates
  - Historical weather data integration
  - Interactive time-series visualizations

- **🤖 Machine Learning Predictions**
  - Short-term deforestation forecasting
  - Scenario-based impact modeling
  - Model performance comparison

- **⚠️ Early Warning System**
  - Identify high-risk deforestation areas
  - Generate PDF reports with key insights
  - Set up email alerts for critical changes

- **🌱 Reforestation Impact Calculator**
  - Estimate CO₂ sequestration potential
  - Calculate biodiversity impact
  - Plan reforestation projects

## 🛠️ Tools & Technologies

- **Data Processing**: Pandas, NumPy, GeoPandas
- **Visualization**: Plotly, Matplotlib, Folium, Streamlit
- **Machine Learning**: Scikit-learn, LightGBM, XGBoost
- **Geospatial Analysis**: Google Earth Engine, Fiona, Shapely
- **Web Framework**: Streamlit
- **APIs**: OpenWeatherMap, Google Earth Engine

## 🤖 Machine Learning Forecasting

A key part of this project is the application of regression‐based machine learning models to forecast deforestation trends in the Brazilian Amazon.

Implemented in `model/Forecast_amazonia.py`, the forecasting workflow is structured into three progressive rounds:

1. **Baseline models**  
   - LightGBM, Lasso Regression, and MLP using default parameters on raw features
2. **Tuned models on normalized data**  
   - Hyperparameter tuning and feature scaling to improve accuracy
3. **Advanced workflows**  
   - LightGBM with early stopping  
   - LassoCV with `TimeSeriesSplit`  
   - MLP inside a `Pipeline` with `StandardScaler` and early stopping

Each model is evaluated on a hold‐out set with standard regression metrics:
- **MAE** (Mean Absolute Error)
- **RMSE** (Root Mean Squared Error)
- **R²** (Coefficient of Determination)

Monthly aggregations of actuals vs. predictions are saved as CSVs (e.g., `round_1_monthly.csv`, `round_2_monthly.csv`, etc.) and visualized to show performance over time.

The final goal is to build robust models capable of anticipating forest loss based on historical patterns and environmental drivers.

## 📌 Objectives

- Combine multiple data sources on deforestation, fire outbreaks, precipitation, population, and land use
- Explore temporal and spatial patterns of forest loss
- Create cleaned, ready‐to‐use datasets for machine learning
- Share insights on Amazon forest degradation based on public and official data
- Predict near‐future deforestation trends to inform policy and conservation

## 🚀 Interactive Report (Streamlit)

The project now includes an [interactive Streamlit report](https://amazoniadeforestation-rlfonseca.streamlit.app/) (`app.py`) that presents:

1. **Introduction & Context**  
2. **Map of Legal Amazon Boundary**  
3. **Exploratory Data Analysis** (EDA)  
   - Numeric summaries, correlation heatmap, annual trends, histograms, boxplots  
4. **Machine Learning Forecasting**  
   - Three “Run Round” buttons (Baseline, Tuned + Normalized, Advanced)  
   - For each round:  
     - Side‐by‐side Plotly chart of MAE/RMSE/R² and a metrics table  
     - Full‐width Plotly monthly “Actual vs. Predicted” plot  
     - A brief 2–3 line summary of that round’s results  
   - Final “Show Final Recommendation” button displays a static summary card highlighting the best model.

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Git
- Google Earth Engine account (for satellite imagery)
- OpenWeatherMap API key (for climate data)

### Installation

1. **Get Started**
   ```bash
   # Install required dependencies
   pip install -r requirements.txt
   ```

2. **Set up a virtual environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy the example .env file
   cp .env.example .env
   ```
   
   Edit the `.env` file and add your API keys:
   ```
   # OpenWeatherMap API Key
   OPENWEATHER_API_KEY=your_api_key_here
   
   # Google Earth Engine (optional)
   # EARTHENGINE_EMAIL=your_email@example.com
   # EARTHENGINE_KEY_PATH=path/to/your/gee_credentials.json
   ```

5. **Set up authentication** (if using Google Earth Engine)
   ```bash
   earthengine authenticate
   ```

6. **Run the application**
   ```bash
   streamlit run app.py
   ```

7. **Access the dashboard**
   Open your web browser and navigate to `http://localhost:8501`/, where you can navigate through the sections and click each “Run Round” button to see results in real time.

## 📂 Project Structure

```
amazon-deforestation/
├── .env.example           # Example environment variables
├── requirements.txt       # Python dependencies
├── app.py                 # Main Streamlit application
├── config.py              # Configuration and constants
│
├── controller/            # Application controllers
│   └── controller.py      # Core application logic
│
├── model/                 # ML models and data processing
│   ├── Forecast_amazonia.py  # Deforestation prediction models
│   ├── Data_cleaner.py    # Data preprocessing and cleaning
│   └── data/              # Data storage (gitignored)
│
├── utils/                 # Utility functions
│   ├── map_utils.py       # Interactive mapping with Folium
│   ├── climate_utils.py   # Climate data processing
│   └── visualization.py   # Plotting and visualization helpers
│
├── outputs/               # Generated outputs (gitignored)
│   ├── EDA/               # Exploratory data analysis outputs
│   └── forecast/          # Model forecasts and predictions
│
└── assets/                # Static assets
    ├── images/            # Image files
    └── styles/            # CSS styles
```

## 🧩 Key Components

### 1. Region Mapping (`utils/map_utils.py`)
- Interactive Folium maps of the Amazon region
- Deforestation hotspots visualization
- Region statistics and data export

### 2. Climate Impact Analysis (`utils/climate_utils.py`)
- Integration with OpenWeatherMap API
- Time-series analysis of climate variables
- Correlation with deforestation patterns

### 3. Machine Learning Models (`model/Forecast_amazonia.py`)
- Time-series forecasting of deforestation
- Multiple model architectures (LightGBM, Lasso, MLP)
- Model evaluation and comparison

### 4. Streamlit Dashboard (`app.py`)
- Interactive data visualization
- Model predictions interface
- Report generation

## 📊 Data Sources

- **Deforestation Data**: INPE (National Institute for Space Research)
- **Satellite Imagery**: Google Earth Engine
- **Climate Data**: OpenWeatherMap API
- **Geospatial Data**: IBGE (Brazilian Institute of Geography and Statistics)

## 🔧 Requirements

Install the required Python packages:

```bash
pip install -r requirements.txt
```

> ⚠️ Note: To run Earth Engine scripts, you need valid EE credentials in `assets/earthengine-project.json`. However, the Streamlit dashboard can run entirely with the cleaned datasets already provided.

## 📊 Data Sources

- **Legal Amazon Shapefile**  
  TerraBrasilis catalogue — [Download link](https://terrabrasilis.dpi.inpe.br/geonetwork/srv/eng/catalog.search#/metadata/d6289e13-c6f3-4103-ba83-13a8452d46cb)
- **DETER Deforestation Alerts**  
  TerraBrasilis catalogue — [Download link](https://terrabrasilis.dpi.inpe.br/geonetwork/srv/por/catalog.search#/metadata/f2153c4a-915b-48a6-8658-963bdce7366c)
- **Fire Outbreaks, Precipitation, Pasture Data**  
  Extracted via Google Earth Engine and stored in a GCS bucket

## 🗂️ Optional Raw Files

If you want to reproduce the entire pipeline from raw geospatial data, you may download:

- 🗺️ **DETER Shapefile (raw alerts)**  
  [Google Drive link](https://drive.google.com/file/d/1ynOiSeX7aQWXz0BBhAEpOm9GMKxVGKBW/view?usp=sharing)
- 🔥 **GeoJSON Fire Outbreaks (FIRMS 2016–2025)**  
  [Google Drive link](https://drive.google.com/file/d/1JtdgzR2VXMZ4hn3CpoNqMrDKm1d7C6BO/view?usp=sharing)

Place them under the appropriate local folders:

```
model/data/shapefile/
model/data/raw/fires/
```

> These large raw files are ignored by Git (in `.gitignore`) due to size.

## 🚧 Roadmap

- ✅ Exploratory and spatial data analysis  
- ✅ Integration of environmental variables: fires, rainfall, land use  
- ✅ Data cleaning and ML dataset preparation  
- ✅ Forecasting Amazon deforestation with LightGBM, Lasso, and MLP  
- ✅ Interactive dashboard (Streamlit)  
- ✅ Add interactive map layer (deforestation over the years)  
- ✅ Deploy dashboard to a cloud service (Streamlit Cloud, Heroku, etc.)


## 📬 Author

**Ricardo Fonseca**  
MBA in Data Science — Autónoma Academy  
[LinkedIn](https://www.linkedin.com/in/ricardolopesfonseca/)
"# Deforestation-" 
