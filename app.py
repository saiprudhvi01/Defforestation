import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_folium import folium_static
import folium

# Local imports
from utils.data_utils import load_data, prepare_data, train_model, predict_future, save_model, load_saved_model
from utils.map_utils import show_region_mapping, create_amazon_map
from utils.climate_utils import show_climate_correlation_ui

def main():
    # Set page config
    st.set_page_config(
        page_title="Indian Forest Monitoring",
        page_icon="🌳",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Sidebar navigation
    st.sidebar.title("🌲 Navigation")
    page = st.sidebar.radio("Go to", [
        "🏠 Home",
        "🗺️ Region Mapping",
        "📊 Data Analysis",
        "🔮 Prediction",
        "🌦️ Climate Impact",
        "📝 Report"
    ])

    # Add custom CSS for better styling
    st.markdown("""
    <style>
        .main-header {font-size: 2.5rem; color: #2e8b57; font-weight: 700; margin-bottom: 0.5rem;}
        .sub-header {font-size: 1.5rem; color: #3c763d; margin-bottom: 1.5rem;}
        .feature-card {border-radius: 10px; padding: 1.5rem; margin-bottom: 1rem; background-color: #f8f9fa;}
        .feature-title {color: #2c3e50; font-weight: 600;}
        .sidebar .sidebar-content {background-color: #f8f9fa;}
        [data-testid="stSidebar"] {background-color: #f8f9fa;}
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar Navigation
    st.sidebar.title('Navigation')
    page = st.sidebar.radio(
        'Go to',
        ['🏠 Home', '🗺️ Region Mapping', '🌦️ Climate Impact', '📊 Data Analysis', '📈 Predictions', '📝 Report']
    )
        
    st.sidebar.markdown('---')
    st.sidebar.markdown('### About')
    st.sidebar.markdown('''
    This application provides insights into deforestation patterns in the Amazon region using satellite data and machine learning.
    
    **Features:**
    - Interactive region mapping
    - Deforestation analytics
    - Predictive modeling
    - Climate impact analysis
    ''')
        
    st.sidebar.markdown('---')
    st.sidebar.markdown('### Data Sources')
    st.sidebar.markdown('''
    - INPE (National Institute for Space Research)
    - TerraBrasilis Platform
    - Google Earth Engine
    - OpenWeatherMap API
    ''')
    
    # Main Content
    if page == '🏠 Home':
        # Main header
        st.markdown(
            "<h1 class='main-header'>🌳 Smart Deforestation Monitoring & Prediction System</h1>",
            unsafe_allow_html=True
        )
        
        # Subheader with description
        st.markdown(
            "<div class='sub-header'>Advanced analytics and predictive modeling for sustainable forest management</div>",
            unsafe_allow_html=True
        )
        
        # Banner image
        st.image(
            'assets/amazonia_forest_banner.jpg',
            use_column_width=True,
        )
        st.markdown('---')
        st.markdown(
            '''
            ### **Welcome to the Smart Deforestation Monitoring & Prediction System**

            The Indian forest regions cover a significant portion of India's territory and are home to one of the world's richest biodiversities.  
            This advanced monitoring system provides real-time insights, predictive analytics, and actionable intelligence to help combat deforestation and promote sustainable forest management.
            
            **Key Features:**
            - 🌍 Interactive region mapping with deforestation hotspots
            - 📊 Comprehensive data analysis and visualization
            - 🔮 Predictive modeling for deforestation trends
            - ⚠️ Early warning system for critical areas
            - ♻️ Reforestation impact calculator
            
            > *Disclaimer: This project was developed as part of the final assessment for an MBA in Data Science, with the primary goal of applying and demonstrating the knowledge and skills acquired throughout the course. All data used was obtained from publicly available sources. While every effort was made to ensure data accuracy and integrity through proper preprocessing, integration, and validation techniques, **some inconsistencies or limitations may still be present**.*
            '''
        )
    
    elif page == '🗺️ Region Mapping':
        show_region_mapping()
        return
        
    elif page == '🌦️ Climate Impact':
        show_climate_correlation_ui()
        return
        
    elif page == '📊 Data Analysis':
        st.title('📊 Data Analysis')
        # Data analysis content will go here
        st.write('Data analysis section coming soon...')
        
    elif page == '🔮 Prediction':
        st.title('🔮 Deforestation Prediction')
        
        # Load or train model
        model = load_saved_model()
        if model is None and 'df' in locals():
            with st.spinner('Training prediction model...'):
                X, y, X_future = prepare_data(df)
                model, score = train_model(X, y)
                save_model(model)
                st.success(f'Model trained successfully! (R² = {score:.3f})')
    # Load the data for other pages
    try:
        df = load_data()
        
        if page == '📊 Data Analysis':
            st.title('📊 Data Analysis')
            
            # Display dataset overview
            st.markdown('### Dataset Overview')
            st.dataframe(df.head())
            
            # Basic statistics
            st.markdown('### Key Statistics')
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric('Total Years', len(df))
            with col2:
                st.metric('Avg. Deforestation Rate', f"{df['deforestation_rate'].mean():.2f}%")
            with col3:
                st.metric('Forest Cover Change', 
                         f"{df['forest_cover'].iloc[-1] - df['forest_cover'].iloc[0]:.1f}%")
            
            # Time series plot
            st.markdown('### Deforestation Trend Over Time')
            fig = px.line(df, x='year', y='deforestation_rate', 
                         title='Annual Deforestation Rate (%)')
            fig.update_layout(xaxis_title='Year', yaxis_title='Deforestation Rate (%)')
            st.plotly_chart(fig, use_container_width=True)
            
            # Correlation analysis
            st.markdown('### Correlation Analysis')
            corr_fig = px.scatter(df, x='rainfall', y='deforestation_rate',
                                trendline='ols',
                                title='Rainfall vs Deforestation Rate')
            corr_fig.update_layout(xaxis_title='Rainfall (mm)', 
                                 yaxis_title='Deforestation Rate (%)')
            st.plotly_chart(corr_fig, use_container_width=True)
            
        elif page == '🔮 Prediction':
            st.title('🔮 Deforestation Prediction')
            
            # Load or train model
            model = load_saved_model()
            if model is None:
                with st.spinner('Training prediction model...'):
                    X, y, X_future = prepare_data(df)
                    model, score = train_model(X, y)
                    save_model(model)
                    st.success(f'Model trained successfully! (R² = {score:.3f})')
            
            # Prepare future data
            X, y, X_future = prepare_data(df)
            
            # Make predictions
            future_years = X_future['year'].tolist()
            predictions = predict_future(model, X_future)
            
            # Create prediction dataframe
            pred_df = pd.DataFrame({
                'year': df['year'].tolist() + future_years,
                'value': df['deforestation_rate'].tolist() + predictions.tolist(),
                'type': ['Historical'] * len(df) + ['Predicted'] * len(future_years)
            })
            
            # Plot predictions
            st.markdown('### Deforestation Rate Forecast')
            fig = px.line(pred_df, x='year', y='value', color='type',
                         title='Historical and Predicted Deforestation Rate (%)',
                         labels={'value': 'Deforestation Rate (%)', 'year': 'Year'})
            fig.update_layout(legend_title_text='Data Type')
            st.plotly_chart(fig, use_container_width=True)
            
            # Show prediction table
            st.markdown('### Forecast Values')
            forecast_df = pd.DataFrame({
                'Year': future_years,
                'Predicted Deforestation Rate (%)': [f"{p:.2f}" for p in predictions]
            })
            st.dataframe(forecast_df, use_container_width=True)
            
            # Add download button for predictions
            csv = forecast_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download Predictions (CSV)",
                data=csv,
                file_name="deforestation_forecast.csv",
                mime="text/csv"
            )
    
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Using sample data for demonstration.")
        df = pd.DataFrame({
            'year': [2020, 2021, 2022],
            'deforestation_rate': [1.5, 1.4, 1.3],
            'forest_cover': [58.5, 58.4, 58.3],
            'rainfall': [1010, 1000, 990]
        })

    # Add content for the Data Analysis page
    try:
        df = load_data()
        
        if page == '📊 Data Analysis':
            st.title('📊 Data Analysis')
            
            # Display dataset overview
            st.markdown('### Dataset Overview')
            st.dataframe(df.head())
            
            # Basic statistics
            st.markdown('### Key Statistics')
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric('Total Years', len(df))
            with col2:
                st.metric('Avg. Deforestation Rate', f"{df['deforestation_rate'].mean():.2f}%")
            with col3:
                st.metric('Forest Cover Change', 
                         f"{df['forest_cover'].iloc[-1] - df['forest_cover'].iloc[0]:.1f}%")
            
            # Time series plot
            st.markdown('### Deforestation Trend Over Time')
            fig = px.line(df, x='year', y='deforestation_rate', 
                         title='Annual Deforestation Rate (%)')
            fig.update_layout(xaxis_title='Year', yaxis_title='Deforestation Rate (%)')
            st.plotly_chart(fig, use_container_width=True)
            
            # Correlation analysis
            st.markdown('### Correlation Analysis')
            corr_fig = px.scatter(df, x='rainfall', y='deforestation_rate',
                                trendline='ols',
                                title='Rainfall vs Deforestation Rate')
            corr_fig.update_layout(xaxis_title='Rainfall (mm)', 
                                 yaxis_title='Deforestation Rate (%)')
            st.plotly_chart(corr_fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Using sample data for demonstration.")
        df = pd.DataFrame({
            'year': [2020, 2021, 2022],
            'deforestation_rate': [1.5, 1.4, 1.3],
            'forest_cover': [58.5, 58.4, 58.3],
            'rainfall': [1010, 1000, 990]
        })
        
        # Add more data analysis components here
        st.markdown('### Key Statistics')
        col1, col2 = st.columns(2)
        with col1:
            st.metric('Total Records', len(df))
            st.metric('Date Range', f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}")
        with col2:
            st.metric('Average Deforestation (ha/day)', f"{df['deforestation_area_ha'].mean():.2f}")
            st.metric('Total Deforestation (ha)', f"{df['deforestation_area_ha'].sum():,.0f}")
        
        # Add a simple time series plot
        st.markdown('### Deforestation Over Time')
        df_monthly = df.resample('M', on='date').sum().reset_index()
        fig = px.line(df_monthly, x='date', y='deforestation_area_ha', 
                     title='Monthly Deforestation in the Amazon (ha)')
        st.plotly_chart(fig, use_container_width=True)
        
    # Add content for the Predictions page
    elif page == '📈 Predictions':
        st.title('📈 Deforestation Predictions')
        st.markdown('### Predictive Modeling')
        st.write('This section will contain predictive models for deforestation trends.')
        
        # Add a placeholder for the prediction interface
        st.markdown('### Model Inputs')
        col1, col2 = st.columns(2)
        with col1:
            forecast_months = st.slider('Forecast Period (months)', 1, 24, 12)
            use_climate_data = st.checkbox('Include climate data')
        with col2:
            model_type = st.selectbox('Select Model', 
                                   ['LightGBM', 'Random Forest', 'Neural Network'])
            
        if st.button('Generate Forecast'):
            with st.spinner('Generating predictions...'):
                # Placeholder for prediction logic
                st.success('Forecast generated successfully!')
                # Display placeholder results
                st.line_chart(pd.DataFrame({
                    'Date': pd.date_range(start='2023-01-01', periods=12, freq='M'),
                    'Predicted Deforestation (ha)': range(100, 1000, 75)
                }).set_index('Date'))
    
    # Add content for the Report page
    elif page == '📝 Report':
        st.title('📝 Full Report')
        
        # Project Overview Section
        st.markdown('### Project Overview')
        st.markdown('''
        This Report is the result of my final MBA project in Data Science, focused on understanding and predicting 
        deforestation patterns in the Brazilian Legal Amazon. The process involved multiple technical and analytical 
        steps, structured around the CRISP-DM methodology, from data extraction to machine learning modeling.
        ''')
        
        # Data Sources Section
        st.markdown('### Data Sources and Preparation')
        st.markdown('''
        The core dataset is based on the DETER deforestation alerts from INPE's TerraBrasilis platform, which provides 
        georeferenced daily records of deforestation in the Legal Amazon. Additional environmental and anthropogenic 
        factors such as wildfire hotspots, rainfall, and land use were extracted from Google Earth Engine and stored 
        in cloud buckets for local processing.
        
        After acquiring the raw data, I performed ETL (Extract, Transform, Load) procedures:
        - Filtering and cleaning shapefiles for the Legal Amazon territory
        - Aggregating data by day, month, and municipality
        - Handling missing values and outliers
        - Creating derived features for analysis
        - Normalizing and scaling data for modeling
        - Integrating multiple sources into a unified time-series dataset
        ''')
        
        # Data Analysis Section
        st.markdown('### Data Analysis and Feature Engineering')
        st.markdown('''
        Using Python, I explored patterns and trends with visual analytics and statistical summaries.
        I then created lag features (e.g., previous day/week/month deforestation), log transformations, 
        and normalized variables to prepare the data for machine learning.
        ''')
        
        # Machine Learning Section
        st.markdown('### Machine Learning Modeling')
        st.markdown('''
        Three rounds of regression-based models were developed to forecast short-term deforestation:
        - **Baseline models**: Models using default parameters, data without normalization applied
        - **Tuned models**: Using pipelines and cross-validation for hyperparameter optimization
        - **Advanced setups**: Including early stopping, scaling, and model selection based on multiple performance metrics

        The final models were evaluated using MAE, RMSE, and R² scores on temporal train-test splits, 
        ensuring robustness and avoiding data leakage.
        
        *Enjoy exploring the results and insights from this project!*
        ''')
        
        # Add a section for key findings
        st.markdown('### Key Findings')
        st.markdown('''
        - **Deforestation Trends**: [Summary of key trends identified]
        - **Key Drivers**: [Main factors influencing deforestation]
        - **Model Performance**: [Summary of model performance]
        - **Policy Implications**: [Key recommendations based on findings]
        ''')
        
        # Add a section for future work
        st.markdown('### Future Work')
        st.markdown('''
        - Integration of higher resolution satellite imagery
        - Real-time monitoring capabilities
    st.markdown('''
    ### About This System
    This system provides comprehensive monitoring and prediction capabilities for Indian forest regions,
    focusing on deforestation patterns, climate impact, and conservation efforts.
    
    **Key Features:**
    - 🗺️ Interactive region mapping with deforestation hotspots
    - 📊 Comprehensive data analysis and visualization
    - 🔮 Predictive modeling for deforestation trends
    - 🌦️ Climate impact analysis
    - ⚠️ Early warning system for critical areas
    ''')
    
elif page == "🗺️ Region Mapping":
    st.title("🗺️ Indian Forest Regions")
    show_region_mapping()
    
elif page == "📊 Data Analysis":
    st.title("📊 Data Analysis")
    try:
        df = load_data()
        
        # Display dataset overview
        st.markdown('### Dataset Overview')
        st.dataframe(df.head())
        
        # Basic statistics
        st.markdown('### Key Statistics')
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('Total Years', len(df))
        with col2:
            st.metric('Avg. Deforestation Rate', f"{df['deforestation_rate'].mean():.2f}%")
        with col3:
            st.metric('Forest Cover Change', 
                     f"{df['forest_cover'].iloc[-1] - df['forest_cover'].iloc[0]:.1f}%")
        
        # Time series plot
        st.markdown('### Deforestation Trend Over Time')
        fig = px.line(df, x='year', y='deforestation_rate', 
                     title='Annual Deforestation Rate (%)')
        fig.update_layout(xaxis_title='Year', yaxis_title='Deforestation Rate (%)')
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Using sample data for demonstration.")
        df = pd.DataFrame({
            'year': [2020, 2021, 2022],
            'deforestation_rate': [1.5, 1.4, 1.3],
            'forest_cover': [58.5, 58.4, 58.3],
            'rainfall': [1010, 1000, 990]
        })
    
elif page == "🔮 Prediction":
    st.title("🔮 Deforestation Prediction")
    
    try:
        df = load_data()
        
        # Load or train model
        model = load_saved_model()
        if model is None:
            with st.spinner('Training prediction model...'):
                X, y, X_future = prepare_data(df)
                model, score = train_model(X, y)
                save_model(model)
                st.success(f'Model trained successfully! (R² = {score:.3f})')
        
        # Make predictions
        X, y, X_future = prepare_data(df)
        future_years = X_future['year'].tolist()
        predictions = predict_future(model, X_future)
        
        # Create prediction dataframe
        pred_df = pd.DataFrame({
            'year': df['year'].tolist() + future_years,
            'value': df['deforestation_rate'].tolist() + predictions.tolist(),
            'type': ['Historical'] * len(df) + ['Predicted'] * len(future_years)
        })
        
        # Plot predictions
        st.markdown('### Deforestation Rate Forecast')
        fig = px.line(pred_df, x='year', y='value', color='type',
                     title='Historical and Predicted Deforestation Rate (%)',
                     labels={'value': 'Deforestation Rate (%)', 'year': 'Year'})
        fig.update_layout(legend_title_text='Data Type')
        st.plotly_chart(fig, use_container_width=True)
        
        # Show prediction table
        st.markdown('### Forecast Values')
        forecast_df = pd.DataFrame({
            'Year': future_years,
            'Predicted Deforestation Rate (%)': [f"{p:.2f}" for p in predictions]
        })
        st.dataframe(forecast_df, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error in prediction: {str(e)}")
    
elif page == "🌦️ Climate Impact":
    show_climate_correlation_ui()
    
elif page == "📝 Report":
    st.title("📝 Full Report")
    st.write("Comprehensive report coming soon...")

st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

# 3) Exploratory Data Analysis
st.subheader('📊 Exploratory Data Analysis')
st.markdown('---')

# 3.1 Load the cleaned dataframe
df = pd.read_csv(DATASET_CLEAN, parse_dates=['date'], index_col='date')

# 3.2 Numeric statistics and Correlation Matrix side by side
num_stats = df.select_dtypes(include='number').describe().round(2)
col1, col_blank, col2 = st.columns([0.45, 0.05, 0.45])
with col1:
    st.markdown('#### 🔢 Numeric Statistics')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
    st.dataframe(num_stats, use_container_width=True)
with col2:
    st.markdown('#### 🔗 Correlation Matrix')
    corr_method = st.selectbox(
        'Choose correlation method:',
        ['Pearson', 'Spearman', 'Kendall']
    )
    corr_mat = df.corr(method=corr_method.lower(), numeric_only=True)
    fig_corr = px.imshow(
        corr_mat,
        text_auto='.2f',
        color_continuous_scale='RdBu_r',
        title=f'Correlation Matrix ({corr_method})'
    )
    st.plotly_chart(fig_corr, use_container_width=True)

# st.markdown('#### Data Overview and Key Relationships')
st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
st.markdown(
'''    
The dataset used in this analysis comprises **3 165 daily observations** from the Brazilian Legal Amazon region, from 2016-08 to 2025-04. It includes four key variables identified as relevant drivers or indicators of deforestation:
- **Deforestation Area (ha)**: daily area in hectares where forest cover was lost.
- **Fires**: number of fire hotspots detected.
- **Precipitation (mm)**: daily rainfall levels.
- **Pasture Area (ha)**: annual pasture extent, assigned to each day to match the granularity of other variables.

From the descriptive statistics, we observe a **highly skewed distribution** of deforestation events, with a median of 0 ha, indicating that most days record no official alerts, while some extreme cases surpass 435k ha.
The presence of such outliers required careful normalization during data preprocessing.
Similarly, the number of fire hotspots varies widely, ranging from 0 to 892 per day, with a mean of 82.65, reinforcing the episodic and spatially concentrated nature of wildfires in the region.
    
The correlation matrix reveals some insights into the interdependence between environmental factors:
- A **moderate positive correlatio**n is observed between the **number of fires and deforestation**, suggesting that fire activity often accompanies forest loss.
- Precipitation shows a **moderate negative correlation** with fires and a weaker inverse relationship with deforestation, indicating that drier periods are more conducive to fire propagation and possibly to forest clearing operations.
''')
st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

# 3.3 Annual charts for each main variable (two per row)
st.markdown('### 📈 Annual Trends')
df_yearly = df.resample('Y').sum()  # 'Y' for year-end frequency
metrics = {
    'deforestation_area_ha': 'Deforestation area (ha)',
    'fires': 'Fires',
    'precipitation_mm': 'Precipitation (mm)',
    'pasture_area_ha': 'Pasture area (ha/day)'
}
metric_items = list(metrics.items())
for i in range(0, len(metric_items), 2):
    cols = st.columns(2)
    for j in range(2):
        if i + j < len(metric_items):
            col_key, label = metric_items[i + j]
            fig_year = px.line(
                x=df_yearly.index.year,
                y=df_yearly[col_key],
                labels={'x': 'Year', 'y': label},
                markers=True,
                title=f'Yearly Total: {label}'
            )
            cols[j].plotly_chart(fig_year, use_container_width=True)


# st.markdown('#### Distribution of variables - Histograms')
st.markdown(
'''
The annual aggregates displayed in the Report provide important temporal context of deforestation in the Legal Amazon.

1. **Deforestation Area (ha)**
Between 2016 and 2024, deforestation shows strong variability. A sharp increase is observed in 2020, likely related to political and enforcement changes during that period. After a drop in 2021, deforestation rose again, peaking in 2024. The drop in 2025 is partial and reflects incomplete data collection for that year.

2. **Fire Incidence**
The number of fire hotspots follows a similar yet noisier pattern, peaking in 2019 and 2024, closely matching deforestation surges. This alignment reinforces the hypothesis of a structural link between fire and forest clearing, as previously suggested in the correlation analysis.

3. **Precipitation (mm)**
Rainfall exhibits less interannual volatility, but the lowest precipitation values in 2016 and 2025 coincide with above-average deforestation years. Notably, the dry year of 2024, which recorded reduced rainfall compared to previous years, aligns with the peak in both fires and forest loss. This pattern supports the negative correlation between precipitation and fire incidence observed earlier.

4. **Pasture Area (ha)**
Pasture area presents a steady upward trend from 2016 to 2024, reflecting continued land conversion for livestock and agriculture. Its' cumulative growth over time may help explain the structural pressures on forest cover. The drop in 2025 is due to data unavailability rather than an actual reduction in pasture area.
''')    
st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

# 3.4 Histograms (two per row)
st.markdown('### 📊 Distribution of variables (Histograms)')
num_cols = df.select_dtypes(include='number').columns.tolist()
for i in range(0, len(num_cols), 2):
    cols = st.columns(2)
    for j in range(2):
        if i + j < len(num_cols):
            col_name = num_cols[i + j]
            fig_hist = px.histogram(
                df,
                x=col_name,
                nbins=30,
                # marginal='box',
                title=f'Histogram of {col_name}'
            )
            cols[j].plotly_chart(fig_hist, use_container_width=True)

st.markdown(
'''
Understanding the distribution of each variable is a crucial step in preparing data for machine learning. It allows us to detect skewness, outliers, and scaling issues that can negatively affect model performance if not addressed.

1. **Deforestation Area (ha)**
The distribution is **highly right-skewed**, with the vast majority of observations clustered at or near **zero hectares**. A small number of extreme events represent very high values, which are likely tied to cumulative or delayed reporting in the DETER alert system. These extreme values have **high influence on the mean**.
    
2. **Fire Incidence**
Similarly, the number of daily fire hotspots follows a **long-tailed distribution**. 
    
3. **Precipitation (mm)**
Unlike the other variables, precipitation exhibits a more **symmetrical, slightly left-skewed** distribution.
    
4. **Pasture Area (ha)**
The histogram reveals an **almost discrete distribution**, reflecting the **yearly update frequency** of this variable, where each value corresponds to a year.  
''')
st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space


# 3.5 Boxplots (two per row)
st.markdown('### 📦 Boxplots')
for i in range(0, len(num_cols), 2):
    cols = st.columns(2)
    for j in range(2):
        if i + j < len(num_cols):
            col_name = num_cols[i + j]
            fig_box = go.Figure()
            fig_box.add_trace(go.Box(y=df[col_name], name=col_name, boxmean=True))
            fig_box.update_layout(
                title=f'Boxplot of {col_name}',
                yaxis_title=col_name,
                showlegend=False,
                margin=dict(l=40, r=40, t=40, b=40),
                height=300
            )
            cols[j].plotly_chart(fig_box, use_container_width=True)
    
st.markdown(
'''
Boxplots offer a compact visual summary of each variable's distribution, highlighting central tendency, dispersion, and the presence of outliers.

1. **Deforestation Area (ha)**
This variable displays an **extreme number of outliers**, far above the upper quartile. While the median is near zero (confirming that most days register no deforestation alerts), there are a significant number of high-impact events. 

2. **Fire Incidence**
The distribution of fire hotspots also contains **many high-end outliers**, especially above the 75th percentile. The central box is compressed, indicating that **most values are tightly concentrated** below ~100.  

3. **Precipitation (mm)**
Precipitation shows a **more symmetrical boxplot**, with a wide interquartile range. Outliers are present but not as extreme as in the previous variables.

4. **Pasture Area (ha)**
This boxplot reflects the **annual update cycle** of this variable: the values are concentrated in **batches**, forming a stepwise pattern. There are **no visible outliers**, and the interquartile range is narrow.
''')
st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space


 # 4) Machine Learning
st.subheader('🤖 Machine Learning - Deforestation Prediction')
st.markdown(
'''
---
The main goal of this project is to **anticipate deforestation in the Brazilian Legal Amazon**, enabling earlier interventions and more effective policymaking. To achieve this, we developed predictive models capable of estimating short-term forest loss based on historical patterns and environmental drivers.

However, before modeling, it was crucial to **prepare the data efficiently**. This involved:

- **Transforming skewed variables** (e.g., deforestation area) using log transformation to stabilize variance;  
- **Normalizing the features** to ensure comparability across different scales;  
- **Engineering lag features** and rolling averages to capture temporal dependencies;  
- **Managing outliers** that could bias learning, especially in fire and deforestation variables.

With the cleaned and enriched dataset, we implemented and compared three different machine learning models:
''')

# 4.1) Show three “cards” explaining each model, using the same colors as the legend
col_lgbm, col_lasso, col_mlp = st.columns(3)

# LightGBM card (blue border/text)
with col_lgbm:
    st.markdown(
        '''
        <div style='
            border: 2px solid #1f77b4;
            border-radius: 12px;
            padding: 10px;
            text-align: center;
```

# ... rest of your code remains the same ...
    st.markdown('---')

    # 3.1 Load the cleaned dataframe
    df = pd.read_csv(DATASET_CLEAN, parse_dates=['date'], index_col='date')

    # 3.2 Numeric statistics and Correlation Matrix side by side
    num_stats = df.select_dtypes(include='number').describe().round(2)
    col1, col_blank, col2 = st.columns([0.45, 0.05, 0.45])
    with col1:
        st.markdown('#### 🔢 Numeric Statistics')
        st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
        st.dataframe(num_stats, use_container_width=True)
    with col2:
        st.markdown('#### 🔗 Correlation Matrix')
        corr_method = st.selectbox(
            'Choose correlation method:',
            ['Pearson', 'Spearman', 'Kendall']
        )
        corr_mat = df.corr(method=corr_method.lower(), numeric_only=True)
        fig_corr = px.imshow(
            corr_mat,
            text_auto='.2f',
            color_continuous_scale='RdBu_r',
            title=f'Correlation Matrix ({corr_method})'
        )
        st.plotly_chart(fig_corr, use_container_width=True)

    # st.markdown('#### Data Overview and Key Relationships')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
    st.markdown(
    '''    
    The dataset used in this analysis comprises **3 165 daily observations** from the Brazilian Legal Amazon region, from 2016-08 to 2025-04. It includes four key variables identified as relevant drivers or indicators of deforestation:
    - **Deforestation Area (ha)**: daily area in hectares where forest cover was lost.
    - **Fires**: number of fire hotspots detected.
    - **Precipitation (mm)**: daily rainfall levels.
    - **Pasture Area (ha)**: annual pasture extent, assigned to each day to match the granularity of other variables.

    From the descriptive statistics, we observe a **highly skewed distribution** of deforestation events, with a median of 0 ha, indicating that most days record no official alerts, while some extreme cases surpass 435k ha.
    The presence of such outliers required careful normalization during data preprocessing.
    Similarly, the number of fire hotspots varies widely, ranging from 0 to 892 per day, with a mean of 82.65, reinforcing the episodic and spatially concentrated nature of wildfires in the region.
    
    The correlation matrix reveals some insights into the interdependence between environmental factors:
    - A **moderate positive correlatio**n is observed between the **number of fires and deforestation**, suggesting that fire activity often accompanies forest loss.
    - Precipitation shows a **moderate negative correlation** with fires and a weaker inverse relationship with deforestation, indicating that drier periods are more conducive to fire propagation and possibly to forest clearing operations.
    ''')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

    

    # 3.3 Annual charts for each main variable (two per row)
    st.markdown('### 📈 Annual Trends')
    df_yearly = df.resample('Y').sum()  # 'Y' for year-end frequency
    metrics = {
        'deforestation_area_ha': 'Deforestation area (ha)',
        'fires': 'Fires',
        'precipitation_mm': 'Precipitation (mm)',
        'pasture_area_ha': 'Pasture area (ha/day)'
    }
    metric_items = list(metrics.items())
    for i in range(0, len(metric_items), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(metric_items):
                col_key, label = metric_items[i + j]
                fig_year = px.line(
                    x=df_yearly.index.year,
                    y=df_yearly[col_key],
                    labels={'x': 'Year', 'y': label},
                    markers=True,
                    title=f'Yearly Total: {label}'
                )
                cols[j].plotly_chart(fig_year, use_container_width=True)


    # st.markdown('#### Distribution of variables - Histograms')
    st.markdown(
    '''
    The annual aggregates displayed in the Report provide important temporal context of deforestation in the Legal Amazon.

    1. **Deforestation Area (ha)**
    Between 2016 and 2024, deforestation shows strong variability. A sharp increase is observed in 2020, likely related to political and enforcement changes during that period. After a drop in 2021, deforestation rose again, peaking in 2024. The drop in 2025 is partial and reflects incomplete data collection for that year.

    2. **Fire Incidence**
    The number of fire hotspots follows a similar yet noisier pattern, peaking in 2019 and 2024, closely matching deforestation surges. This alignment reinforces the hypothesis of a structural link between fire and forest clearing, as previously suggested in the correlation analysis.

    3. **Precipitation (mm)**
    Rainfall exhibits less interannual volatility, but the lowest precipitation values in 2016 and 2025 coincide with above-average deforestation years. Notably, the dry year of 2024, which recorded reduced rainfall compared to previous years, aligns with the peak in both fires and forest loss. This pattern supports the negative correlation between precipitation and fire incidence observed earlier.

    4. **Pasture Area (ha)**
    Pasture area presents a steady upward trend from 2016 to 2024, reflecting continued land conversion for livestock and agriculture. Its' cumulative growth over time may help explain the structural pressures on forest cover. The drop in 2025 is due to data unavailability rather than an actual reduction in pasture area.
    ''')    
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

    # 3.4 Histograms (two per row)
    st.markdown('### 📊 Distribution of variables (Histograms)')
    num_cols = df.select_dtypes(include='number').columns.tolist()
    for i in range(0, len(num_cols), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(num_cols):
                col_name = num_cols[i + j]
                fig_hist = px.histogram(
                    df,
                    x=col_name,
                    nbins=30,
                    # marginal='box',
                    title=f'Histogram of {col_name}'
                )
                cols[j].plotly_chart(fig_hist, use_container_width=True)

    st.markdown(
    '''
    Understanding the distribution of each variable is a crucial step in preparing data for machine learning. It allows us to detect skewness, outliers, and scaling issues that can negatively affect model performance if not addressed.

    1. **Deforestation Area (ha)**
    The distribution is **highly right-skewed**, with the vast majority of observations clustered at or near **zero hectares**. A small number of extreme events represent very high values, which are likely tied to cumulative or delayed reporting in the DETER alert system. These extreme values have **high influence on the mean**.
    
    2. **Fire Incidence**
    Similarly, the number of daily fire hotspots follows a **long-tailed distribution**. 
    
    3. **Precipitation (mm)**
    Unlike the other variables, precipitation exhibits a more **symmetrical, slightly left-skewed** distribution.
    
    4. **Pasture Area (ha)**
    The histogram reveals an **almost discrete distribution**, reflecting the **yearly update frequency** of this variable, where each value corresponds to a year.  
    ''')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space


    # 3.5 Boxplots (two per row)
    st.markdown('### 📦 Boxplots')
    for i in range(0, len(num_cols), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(num_cols):
                col_name = num_cols[i + j]
                fig_box = go.Figure()
                fig_box.add_trace(go.Box(y=df[col_name], name=col_name, boxmean=True))
                fig_box.update_layout(
                    title=f'Boxplot of {col_name}',
                    yaxis_title=col_name,
                    showlegend=False,
                    margin=dict(l=40, r=40, t=40, b=40),
                    height=300
                )
                cols[j].plotly_chart(fig_box, use_container_width=True)
    
    st.markdown(
    '''
    Boxplots offer a compact visual summary of each variable's distribution, highlighting central tendency, dispersion, and the presence of outliers.

    1. **Deforestation Area (ha)**
    This variable displays an **extreme number of outliers**, far above the upper quartile. While the median is near zero (confirming that most days register no deforestation alerts), there are a significant number of high-impact events. 

    2. **Fire Incidence**
    The distribution of fire hotspots also contains **many high-end outliers**, especially above the 75th percentile. The central box is compressed, indicating that **most values are tightly concentrated** below ~100.  

    3. **Precipitation (mm)**
    Precipitation shows a **more symmetrical boxplot**, with a wide interquartile range. Outliers are present but not as extreme as in the previous variables.

    4. **Pasture Area (ha)**
    This boxplot reflects the **annual update cycle** of this variable: the values are concentrated in **batches**, forming a stepwise pattern. There are **no visible outliers**, and the interquartile range is narrow.
    ''')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space


     # 4) Machine Learning
    st.subheader('🤖 Machine Learning - Deforestation Prediction')
    st.markdown(
    '''
    ---
    The main goal of this project is to **anticipate deforestation in the Brazilian Legal Amazon**, enabling earlier interventions and more effective policymaking. To achieve this, we developed predictive models capable of estimating short-term forest loss based on historical patterns and environmental drivers.

    However, before modeling, it was crucial to **prepare the data efficiently**. This involved:

    - **Transforming skewed variables** (e.g., deforestation area) using log transformation to stabilize variance;  
    - **Normalizing the features** to ensure comparability across different scales;  
    - **Engineering lag features** and rolling averages to capture temporal dependencies;  
    - **Managing outliers** that could bias learning, especially in fire and deforestation variables.

    With the cleaned and enriched dataset, we implemented and compared three different machine learning models:
    ''')

    # 4.1) Show three “cards” explaining each model, using the same colors as the legend
    col_lgbm, col_lasso, col_mlp = st.columns(3)

    # LightGBM card (blue border/text)
    with col_lgbm:
        st.markdown(
            '''
            <div style='
                border: 2px solid #1f77b4;
                border-radius: 12px;
                padding: 10px;
                text-align: center;
                margin-bottom: 8px;
            '>
                <h4 style='margin: 0; color: #1f77b4;'>LightGBM</h4>
            </div>
            ''',
            unsafe_allow_html=True,
        )
        st.markdown(
            '''
            - Uses gradient boosting on decision trees  
            - Great for large datasets and capturing non-linear relationships  
            '''
        )

    # Lasso card (orange border/text)
    with col_lasso:
        st.markdown(
            '''
            <div style='
                border: 2px solid #ff7f0e;
                border-radius: 12px;
                padding: 10px;
                text-align: center;
                margin-bottom: 8px;
            '>
                <h4 style='margin: 0; color: #ff7f0e;'>Lasso</h4>
            </div>
            ''',
            unsafe_allow_html=True,
        )
        st.markdown(
            '''
            - Linear regression with L₁ regularization  
            - Good for feature selection and preventing overfitting  
            '''
        )

    # MLP card (red border/text)
    with col_mlp:
        st.markdown(
            '''
            <div style='
                border: 2px solid #d62728;
                border-radius: 12px;
                padding: 10px;
                text-align: center;
                margin-bottom: 8px;
            '>
                <h4 style='margin: 0; color: #d62728;'>MLP</h4>
            </div>
            ''',
            unsafe_allow_html=True,
        )
        st.markdown(
            '''
            - A feed-forward neural network with hidden layers  
            - Useful for capturing complex, non-linear patterns in the data  
            '''
        )

    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
    st.markdown(
        '''
        To ensure a rigorous evaluation, we designed the modeling pipeline around **three rounds of testing**, each with increasing levels of sophistication:

        1. **Round 1 - Baseline models**  
        Initial models with minimal preprocessing and default parameters, to establish reference performance.

        2. **Round 2 - Hyperparameter tuning**  
        Models optimized via grid search and cross-validation, with normalized input data.

        3. **Round 3 - Advanced techniques**  
        Introduction of pipelines, early stopping, and additional validation steps to improve generalization and prevent overfitting.

        This structured approach allowed us not only to identify the best-performing model, but also to understand **how data preparation and model configuration affect forecasting quality**, ensuring both robustness and transparency in the modeling process.
        ''')
    st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

    # 4.2) Initialize session_state flags / objects if missing
    if 'forecast_obj' not in st.session_state:
        st.session_state.forecast_obj = None
    if 'round1_done' not in st.session_state:
        st.session_state.round1_done = False
    if 'round2_done' not in st.session_state:
        st.session_state.round2_done = False
    if 'round3_done' not in st.session_state:
        st.session_state.round3_done = False

    # --- Round 1 ---
    def run_round1():
        # Instead of retraining, load metrics for Round 1 from the three CSVs
        lgb_df = pd.read_csv(
            os.path.join(OUTPUT_FORECAST_DIR, 'lightgbm_metrics_across_rounds.csv'),
            index_col=0
        )
        lasso_df = pd.read_csv(
            os.path.join(OUTPUT_FORECAST_DIR, 'lasso_metrics_across_rounds.csv'),
            index_col=0
        )
        mlp_df = pd.read_csv(
            os.path.join(OUTPUT_FORECAST_DIR, 'mlp_metrics_across_rounds.csv'),
            index_col=0
        )

        # Extract the “Round 1” row for each model family and build a dictionary of results
        results = {
            'LightGBM': {
                'MAE':   float(lgb_df.loc['Round 1', 'MAE']),
                'RMSE':  float(lgb_df.loc['Round 1', 'RMSE']),
                'R2':    float(lgb_df.loc['Round 1', 'R2']),
            },
            'Lasso': {
                'MAE':   float(lasso_df.loc['Round 1', 'MAE']),
                'RMSE':  float(lasso_df.loc['Round 1', 'RMSE']),
                'R2':    float(lasso_df.loc['Round 1', 'R2']),
            },
            'MLP': {
                'MAE':   float(mlp_df.loc['Round 1', 'MAE']),
                'RMSE':  float(mlp_df.loc['Round 1', 'RMSE']),
                'R2':    float(mlp_df.loc['Round 1', 'R2']),
            },
        }

        st.session_state.results_round1 = results
        
        st.session_state.round1_done = True
        
    with st.expander("ℹ️ Show configuration details for Round 1", expanded=False):
        st.markdown('''
        **Round 1 - Baseline Models**
    
        - All models are trained on raw features without normalization  
        - **LightGBM**: `n_estimators=100`, `learning_rate=0.1`  
        - **Lasso**: `alpha=0.01`, `max_iter=10,000`  
        - **MLP**: `(64, 32)` hidden layers, `max_iter=500`  
    
        This establishes a reference to evaluate gains in future rounds.
        ''')
        
    if not st.session_state.round1_done:
        st.button('Run Round 1', key='btn_run_r1', on_click=run_round1)
    else:
        col1, col2 = st.columns(2)
        with col1:
            plot_metrics_plotly(
                st.session_state.results_round1,
                title='Round 1: MAE / RMSE / R² (All Models)'
            )
        with col2:
            st.markdown('<br><br><br>', unsafe_allow_html=True)
            df1 = pd.DataFrame(st.session_state.results_round1).T.rename_axis('Model')
            st.dataframe(df1.round(4), use_container_width=True)

        plot_monthly_deforestation('Round 1')
        st.markdown('<br>', unsafe_allow_html=True)
        st.markdown(
            '''
            LightGBM made the closest predictions (error ~3.4) and explained about 39% of the variation, beating Lasso and MLP.
            
            Lasso was okay (error ~3.5, explained ~37%), and MLP struggled the most (error ~5.5, negative R²), showing that simple tree-based models work better on these raw features.
            '''
        )

    # --- Round 2 ---
    if st.session_state.round1_done:
        def run_round2():
            # Load metrics for Round 2
            lgb_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'lightgbm_metrics_across_rounds.csv'),
                index_col=0
            )
            lasso_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'lasso_metrics_across_rounds.csv'),
                index_col=0
            )
            mlp_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'mlp_metrics_across_rounds.csv'),
                index_col=0
            )

            results = {
                'LightGBM': {
                    'MAE':   float(lgb_df.loc['Round 2', 'MAE']),
                    'RMSE':  float(lgb_df.loc['Round 2', 'RMSE']),
                    'R2':    float(lgb_df.loc['Round 2', 'R2']),
                },
                'Lasso': {
                    'MAE':   float(lasso_df.loc['Round 2', 'MAE']),
                    'RMSE':  float(lasso_df.loc['Round 2', 'RMSE']),
                    'R2':    float(lasso_df.loc['Round 2', 'R2']),
                },
                'MLP': {
                    'MAE':   float(mlp_df.loc['Round 2', 'MAE']),
                    'RMSE':  float(mlp_df.loc['Round 2', 'RMSE']),
                    'R2':    float(mlp_df.loc['Round 2', 'R2']),
                },
            }

            st.session_state.results_round2 = results
            st.session_state.round2_done = True
            
        with st.expander("ℹ️ Show configuration details for Round 2", expanded=False):
            st.markdown('''
            **Round 2 - Tuned & Normalized**
        
            - All input features are normalized (StandardScaler)  
            - **LightGBM**: `n_estimators=300`, `learning_rate=0.1`, `max_depth=12`  
            - **Lasso**: `alpha=0.1`, `max_iter=20,000`  
            - **MLP**: `(128, 64, 32)` hidden layers, `max_iter=1000`  
        
            This round tests if tuning + scaling improves prediction performance.
            ''')
        
        if not st.session_state.round2_done:
            st.button('Run Round 2', key='btn_run_r2', on_click=run_round2)
        else:
            col3, col4 = st.columns(2)
            with col3:
                plot_metrics_plotly(
                    st.session_state.results_round2,
                    title='Round 2: MAE / RMSE / R² (All Models)'
                )
            with col4:
                st.markdown('<br><br><br>', unsafe_allow_html=True)
                df2 = pd.DataFrame(st.session_state.results_round2).T.rename_axis('Model')
                st.dataframe(df2.round(4), use_container_width=True)

            plot_monthly_deforestation('Round 2')
            st.markdown('<br>', unsafe_allow_html=True)
            st.markdown(
                '''
                After tuning and scaling, LightGBM's RMSE rose slightly to ~3.58 (R² ≈ 0.33), and Lasso stayed about the same (RMSE ≈ 3.51, R² ≈ 0.36).
                
                The MLP produced wildly exaggerated predictions - spiking to tens of millions of hectares in some months - which shows it is still unstable (RMSE ≈ 4.91, negative R²).
                
                In short, none of the models improved over Round 1, and the MLP's huge outliers underscore that LightGBM remains the most reliable choice.
                '''
            )

    # --- Round 3 ---
    if st.session_state.round2_done:
        def run_round3():
            # Load metrics for Round 3
            lgb_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'lightgbm_metrics_across_rounds.csv'),
                index_col=0
            )
            lasso_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'lasso_metrics_across_rounds.csv'),
                index_col=0
            )
            mlp_df = pd.read_csv(
                os.path.join(OUTPUT_FORECAST_DIR, 'mlp_metrics_across_rounds.csv'),
                index_col=0
            )

            results = {
                'LightGBM': {
                    'MAE':   float(lgb_df.loc['Round 3', 'MAE']),
                    'RMSE':  float(lgb_df.loc['Round 3', 'RMSE']),
                    'R2':    float(lgb_df.loc['Round 3', 'R2']),
                },
                'Lasso': {
                    'MAE':   float(lasso_df.loc['Round 3', 'MAE']),
                    'RMSE':  float(lasso_df.loc['Round 3', 'RMSE']),
                    'R2':    float(lasso_df.loc['Round 3', 'R2']),
                },
                'MLP': {
                    'MAE':   float(mlp_df.loc['Round 3', 'MAE']),
                    'RMSE':  float(mlp_df.loc['Round 3', 'RMSE']),
                    'R2':    float(mlp_df.loc['Round 3', 'R2']),
                },
            }

            st.session_state.results_round3 = results
            st.session_state.round3_done = True
            
        with st.expander("ℹ️ Show configuration details for Round 3", expanded=False):
            st.markdown('''
            **Round 3 - Advanced Techniques**
        
            - **LightGBM**: same as Round 2 but with **early stopping (50 rounds)**  
            - **LassoCV**: automatic alpha selection using **TimeSeriesSplit (5 folds)**  
            - **MLP Pipeline**: `(128, 64, 32)` layers + StandardScaler + **early stopping**  
        
            This round emphasizes model robustness and generalization.
            ''')

        if not st.session_state.round3_done:
            st.button('Run Round 3', key='btn_run_r3', on_click=run_round3)
        else:
            col5, col6 = st.columns(2)
            with col5:
                plot_metrics_plotly(
                    st.session_state.results_round3,
                    title='Round 3: MAE / RMSE / R² (All Models)'
                )
            with col6:
                st.markdown('<br><br><br>', unsafe_allow_html=True)
                df3 = pd.DataFrame(st.session_state.results_round3).T.rename_axis('Model')
                st.dataframe(df3.round(4), use_container_width=True)

            plot_monthly_deforestation('Round 3')
            st.markdown('<br>', unsafe_allow_html=True)
            st.markdown(
                '''
                With early stopping and cross-validation, LightGBM ES again wins (RMSE ≈ 3.36, R² ≈ 0.41), slightly ahead of the MLP pipeline (RMSE ≈ 3.48, R² ≈ 0.37) and LassoCV (RMSE ≈ 3.49, R² ≈ 0.37).
                
                The MLP pipeline has improved dramatically - no extreme spikes - but LightGBM ES remains the most accurate and reliable choice.
                '''
            )


    # --- Final Recommendation ---
    if st.session_state.round3_done:
        st.markdown('---')
        # Show a button; only when the user clicks does the recommendation appear
        if st.button('🎯 Show Final Recommendation', key='btn_final_rec'):
            st.markdown('## 🎯 Final Recommendation')

            st.markdown(
                '''
                After comparing MAE, RMSE, and R² across all three model families and all three rounds, the clear winner is:
                ''')
            
            st.markdown(
                '''
                <div style='
                    border: 2px solid #1f77b4;
                    border-radius: 12px;
                    padding: 15px;
                    max-width: 420px;
                    margin: 5px 0px;
                '>
                <h4 style='margin: 0 0 8px 0; color: #1f77b4; text-align: center;'>
                    🏆 LightGBM with early stopping
                </h4>
                <ul style='margin-top: 4px; margin-left: 20px;'>
                    <li>MAE = 2.6350</li>
                    <li>RMSE = 3.3602 ← lowest of all 9 configurations</li>
                    <li>R² = 0.4147 ← highest R² among the Round 3 models</li>
                </ul>
                </div>
                ''',
                unsafe_allow_html=True,
            )
            st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space

            st.markdown(
                '''
                **LightGBM with early stopping** achieved the smallest RMSE on the hold-out set (3.3602), while also maintaining the best R² (0.4147).

                Because the goal is to minimize RMSE (and maximize R²), LightGBM (Advanced, Round 3) is the recommended model:

                1. **Best Accuracy**  
                - Its RMSE of 3.3602 is the lowest among all model+round combinations.
                2. **Strong Explanatory Power**  
                - R² of 0.4147 means it explains about 41% of the variance on unseen data.
                3. **Speed & Flexibility**  
                - LightGBM trains relatively quickly and handles non-linear patterns well.  
                - Early stopping in Round 3 also prevents overfitting, making the model more robust. 
                '''
            )

            st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
            st.markdown('## 🌍 Conclusion and Future Research')            
            st.markdown(
                '''            
                ---
                This project demonstrated how public data and open-source tools can be combined to analyze and forecast daily deforestation in the Brazilian Amazon.
            
                The exploratory analysis revealed seasonal trends and an association between deforestation, fire outbreaks, and rainfall - highlighting the complexity of the phenomenon. While no definitive long-term growth trend was observed, the high variability reinforces the need for proactive monitoring tools.
            
                The predictive modeling workflow confirmed that a robust, well-validated LightGBM model can capture part of this variability and offer meaningful forecasts. These results suggest that machine learning can be a valuable ally in supporting early interventions and environmental policy decisions.
            
                **Suggestions for future research** include incorporating detailed socioeconomic and land-use variables, exploring advanced deep learning models and moving toward spatially disaggregated forecasts at the municipal or regional level.
                '''
            )
            st.markdown('<br>', unsafe_allow_html=True)             # HTML spacer: line-breaks worth of vertical space
            st.markdown(    
                '''
                >🌱*If we want to change the future of the forest, we must first understand its present - and data is one of the strongest tools we have to do so.*

            ---
            I hope you enjoyed this report as much as I enjoyed creating it!
            If you have any questions, feedback, or suggestions for improvement, please feel free to reach out.
            '''
            )

            # Footer space
            st.markdown("<div style='margin-top: 40px;'></div>", unsafe_allow_html=True)


if __name__ == '__main__':
    main()
