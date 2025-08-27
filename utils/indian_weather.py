import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_sample_weather_data():
    """Generate sample weather data for Indian regions"""
    regions = [
        'Western Ghats', 'Eastern Ghats', 'Northeast India', 
        'Central India', 'Himalayan Foothills'
    ]
    
    # Generate date range for the last 5 years
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*5)
    dates = pd.date_range(start_date, end_date, freq='MS')  # Monthly data
    
    data = []
    for region in regions:
        # Base values for each region
        base_temp = np.random.uniform(20, 30)  # Base temperature
        base_rain = np.random.uniform(50, 200)  # Base rainfall
        
        for date in dates:
            # Add seasonality
            month = date.month
            if month in [6, 7, 8, 9]:  # Monsoon season
                rainfall = base_rain * np.random.uniform(1.5, 3.0)
                temp = base_temp - np.random.uniform(2, 5)
            elif month in [3, 4, 5]:  # Summer
                rainfall = base_rain * 0.3
                temp = base_temp + np.random.uniform(2, 5)
            else:  # Winter
                rainfall = base_rain * 0.5
                temp = base_temp - np.random.uniform(0, 3)
                
            # Add some random variation
            temp += np.random.normal(0, 2)
            rainfall = max(0, rainfall * np.random.uniform(0.8, 1.2))
            
            data.append({
                'date': date,
                'region': region,
                'temperature_c': round(temp, 1),
                'rainfall_mm': round(rainfall, 1),
                'humidity_percent': int(np.random.uniform(50, 90)),
                'wind_speed_kmh': round(np.random.uniform(5, 20), 1)
            })
    
    return pd.DataFrame(data)

def get_region_weather(region_name):
    """Get weather data for a specific Indian region"""
    df = get_sample_weather_data()
    return df[df['region'] == region_name].copy()

def get_current_weather(region_name):
    """Get current weather for a specific Indian region"""
    df = get_sample_weather_data()
    latest_dates = df.groupby('region')['date'].idxmax()
    latest_data = df.loc[latest_dates]
    return latest_data[latest_data['region'] == region_name].iloc[0].to_dict()
