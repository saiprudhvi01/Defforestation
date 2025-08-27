"""
Climate Change Correlation Module
-------------------------------
This module provides functionality to analyze the correlation between climate data and deforestation patterns.
It integrates with OpenWeatherMap API to fetch historical and current weather data for the Amazon region.
"""

import os
import requests
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import plotly.graph_objects as go
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
BASE_URL = "http://api.openweathermap.org/data/2.5"

# Amazon region coordinates (approximate center)
AMAZON_COORDS = {
    'lat': -3.4653,
    'lon': -62.2159,
    'name': 'Amazon Basin'
}

def get_historical_weather(lat, lon, start_date, end_date):
    """
    Get historical weather data for a specific location and date range.
    
    Args:
        lat (float): Latitude of the location
        lon (float): Longitude of the location
        start_date (str): Start date in 'YYYY-MM-DD' format
        end_date (str): End date in 'YYYY-MM-DD' format
        
    Returns:
        pd.DataFrame: DataFrame containing historical weather data
    """
    # Convert dates to timestamps
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')
    
    # Initialize an empty list to store all data
    all_data = []
    
    # Loop through each day in the date range
    current_dt = start_dt
    while current_dt <= end_dt:
        timestamp = int(current_dt.timestamp())
        
        # Make API request
        url = f"{BASE_URL}/onecall/timemachine?lat={lat}&lon={lon}&dt={timestamp}&appid={OPENWEATHER_API_KEY}&units=metric"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            # Extract relevant data from the response
            for hour in data.get('hourly', []):
                row = {
                    'datetime': datetime.fromtimestamp(hour['dt']),
                    'temp': hour['temp'],
                    'feels_like': hour['feels_like'],
                    'pressure': hour['pressure'],
                    'humidity': hour['humidity'],
                    'dew_point': hour['dew_point'],
                    'uvi': hour.get('uvi', None),
                    'clouds': hour['clouds'],
                    'wind_speed': hour['wind_speed'],
                    'wind_deg': hour['wind_deg'],
                    'weather_main': hour['weather'][0]['main'],
                    'weather_desc': hour['weather'][0]['description']
                }
                all_data.append(row)
                
        except Exception as e:
            st.warning(f"Could not fetch data for {current_dt.strftime('%Y-%m-%d')}: {str(e)}")
        
        # Move to next day
        current_dt += timedelta(days=1)
    
    # Convert to DataFrame and clean up
    if not all_data:
        return pd.DataFrame()
        
    df = pd.DataFrame(all_data)
    df.set_index('datetime', inplace=True)
    
    # Resample to daily data
    daily_df = df.resample('D').agg({
        'temp': 'mean',
        'feels_like': 'mean',
        'pressure': 'mean',
        'humidity': 'mean',
        'dew_point': 'mean',
        'uvi': 'mean',
        'clouds': 'mean',
        'wind_speed': 'mean',
        'wind_deg': 'mean',
        'weather_main': lambda x: x.mode()[0] if not x.empty else None,
        'weather_desc': lambda x: x.mode()[0] if not x.empty else None
    })
    
    return daily_df

def plot_climate_deforestation_correlation(climate_data, deforestation_data, climate_var='temp', window=30):
    """
    Plot the correlation between climate data and deforestation.
    
    Args:
        climate_data (pd.DataFrame): Climate data from get_historical_weather
        deforestation_data (pd.DataFrame): Deforestation data with a 'deforestation' column
        climate_var (str): Climate variable to plot ('temp', 'humidity', etc.)
        window (int): Rolling window size for moving average
        
    Returns:
        plotly.graph_objects.Figure: The plotly figure object
    """
    # Make a copy of the data to avoid modifying the original
    plot_df = climate_data[[climate_var]].copy()
    
    # Add deforestation data if available
    if deforestation_data is not None and 'deforestation' in deforestation_data.columns:
        plot_df = plot_df.join(deforestation_data['deforestation'], how='left')
    
    # Calculate rolling averages
    plot_df[f'{climate_var}_rolling'] = plot_df[climate_var].rolling(window=window).mean()
    if 'deforestation' in plot_df.columns:
        plot_df['deforestation_rolling'] = plot_df['deforestation'].rolling(window=window).mean()
    
    # Create figure with secondary y-axis
    fig = go.Figure()
    
    # Add climate data trace
    fig.add_trace(
        go.Scatter(
            x=plot_df.index,
            y=plot_df[f'{climate_var}_rolling'],
            name=f'{climate_var.title()} ({window}-day avg)',
            line=dict(color='#1f77b4')
        )
    )
    
    # Add deforestation trace if available
    if 'deforestation_rolling' in plot_df.columns:
        fig.add_trace(
            go.Scatter(
                x=plot_df.index,
                y=plot_df['deforestation_rolling'],
                name=f'Deforestation ({window}-day avg)',
                yaxis='y2',
                line=dict(color='#ff7f0e')
            )
        )
    
    # Update layout
    fig.update_layout(
        title=f'Climate-Deforestation Correlation: {climate_var.title()}',
        xaxis_title='Date',
        yaxis_title=f'{climate_var.title()} ({get_climate_unit(climate_var)})',
        yaxis2=dict(
            title='Deforestation (ha)',
            overlaying='y',
            side='right',
            showgrid=False
        ) if 'deforestation_rolling' in plot_df.columns else None,
        hovermode='x unified',
        template='plotly_white',
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        )
    )
    
    return fig

def get_climate_unit(variable):
    """Get the appropriate unit for a climate variable"""
    units = {
        'temp': '°C',
        'feels_like': '°C',
        'pressure': 'hPa',
        'humidity': '%',
        'dew_point': '°C',
        'uvi': 'Index',
        'clouds': '%',
        'wind_speed': 'm/s',
        'wind_deg': 'degrees'
    }
    return units.get(variable, '')

def show_climate_correlation_ui():
    """Display the climate correlation UI in Streamlit"""
    st.markdown("## 🌦️ Climate Change Correlation")
    
    # Add a warning about API key
    if OPENWEATHER_API_KEY == 'your_api_key_here':
        st.warning(
            "⚠️ Please set the OPENWEATHER_API_KEY environment variable to fetch real weather data. "
            "Using sample data for demonstration."
        )
    
    # Create columns for layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Date range selector
        st.markdown("### 📅 Date Range")
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=365)  # Default to 1 year
        
        date_range = st.date_input(
            "Select date range:",
            value=(start_date, end_date),
            min_value=end_date - timedelta(days=365*5),  # Max 5 years back
            max_value=end_date,
            format="YYYY-MM-DD"
        )
        
        # Climate variable selector
        st.markdown("### 🌡️ Climate Variables")
        climate_var = st.selectbox(
            "Select climate variable:",
            options=['temp', 'humidity', 'precipitation', 'wind_speed', 'cloud_cover'],
            format_func=lambda x: x.replace('_', ' ').title()
        )
        
        # Rolling window
        window = st.slider("Rolling average window (days):", 1, 90, 30)
        
        # Add a button to fetch data
        fetch_data = st.button("📊 Analyze Climate Impact", type="primary")
    
    with col2:
        st.markdown("### 📍 Location")
        st.map(pd.DataFrame({
            'lat': [AMAZON_COORDS['lat']],
            'lon': [AMAZON_COORDS['lon']]
        }), zoom=4)
        
        st.markdown(f"**Selected Location:** {AMAZON_COORDS['name']}")
        st.markdown(f"**Coordinates:** {AMAZON_COORDS['lat']:.4f}°N, {AMAZON_COORDS['lon']:.4f}°E")
    
    # Display results when button is clicked
    if fetch_data and len(date_range) == 2:
        with st.spinner('Fetching and analyzing climate data...'):
            # Convert dates to strings
            start_date_str = date_range[0].strftime('%Y-%m-%d')
            end_date_str = date_range[1].strftime('%Y-%m-%d')
            
            # Get climate data
            climate_data = get_historical_weather(
                AMAZON_COORDS['lat'],
                AMAZON_COORDS['lon'],
                start_date_str,
                end_date_str
            )
            
            # TODO: Get actual deforestation data for the same period
            # For now, create sample data
            if not climate_data.empty:
                # Create sample deforestation data (in a real app, this would come from your dataset)
                np.random.seed(42)
                sample_deforestation = pd.DataFrame({
                    'deforestation': np.random.uniform(0, 100, size=len(climate_data))
                }, index=climate_data.index)
                
                # Plot the correlation
                fig = plot_climate_deforestation_correlation(
                    climate_data,
                    sample_deforestation,
                    climate_var=climate_var,
                    window=window
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Add interpretation
                st.markdown("### 📊 Analysis")
                st.markdown("""
                This visualization shows the relationship between climate variables and deforestation rates over time.
                - **Blue line**: Shows the {}-day rolling average of {}.
                - **Orange line**: Shows the {}-day rolling average of deforestation (sample data).
                
                Look for patterns where changes in climate variables might correlate with changes in deforestation rates.
                """.format(window, climate_var.replace('_', ' '), window))
                
                # Add download button for the data
                st.download_button(
                    label="📥 Download Climate Data",
                    data=climate_data.to_csv().encode('utf-8'),
                    file_name=f"climate_data_{climate_var}_{start_date_str}_to_{end_date_str}.csv",
                    mime="text/csv"
                )
            else:
                st.error("No climate data available for the selected date range. Please try different dates.")
    elif fetch_data:
        st.warning("Please select a valid date range.")
    else:
        # Show instructions when the page first loads
        st.info("""
        ℹ️ **How to use this tool:**
        1. Select a date range for analysis (up to 5 years)
        2. Choose a climate variable to analyze
        3. Adjust the rolling average window to smooth the data
        4. Click 'Analyze Climate Impact' to view the correlation
        
        Note: This is a demonstration using sample data. For full functionality, please set up an OpenWeatherMap API key.
        """)
