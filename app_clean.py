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

    # Page handlers
    if page == "🏠 Home":
        st.title("🌳 Indian Forest Monitoring System")
        st.markdown("### Welcome to the Smart Deforestation Monitoring & Prediction System")
        
        # Banner image
        st.image(
            'assets/amazonia_forest_banner.jpg',
            use_column_width=True,
            caption='Indian Forest Regions'
        )
        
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
            
            # Add download button for predictions
            csv = forecast_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download Predictions (CSV)",
                data=csv,
                file_name="deforestation_forecast.csv",
                mime="text/csv"
            )
            
        except Exception as e:
            st.error(f"Error in prediction: {str(e)}")
    
    elif page == "🌦️ Climate Impact":
        show_climate_correlation_ui()
        
    elif page == "📝 Report":
        st.title("📝 Full Report")
        st.write("Comprehensive report coming soon...")

if __name__ == "__main__":
    main()
