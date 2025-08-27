import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

MODEL_PATH = 'models/indian_forest_model.joblib'

def generate_sample_data():
    """Generate sample deforestation data for Indian regions"""
    np.random.seed(42)
    
    # Create date range for 10 years
    dates = pd.date_range('2013-01-01', '2023-12-31', freq='M')
    regions = ['Western Ghats', 'Eastern Ghats', 'Northeast India', 'Central India', 'Himalayan Foothills']
    
    data = []
    for region in regions:
        # Base values for each region
        base_rate = np.random.uniform(0.1, 1.5)  # Base deforestation rate
        
        # Add seasonality and trend
        for i, date in enumerate(dates):
            # Yearly seasonality
            month = date.month
            if month in [3, 4, 5]:  # Summer - higher deforestation
                rate = base_rate * 1.5
            elif month in [6, 7, 8, 9]:  # Monsoon - lower deforestation
                rate = base_rate * 0.7
            else:  # Winter
                rate = base_rate
                
            # Add some random variation
            rate *= np.random.uniform(0.8, 1.2)
            
            # Add a slight decreasing trend over years
            year_factor = 1 - (date.year - 2013) * 0.02  # 2% decrease per year
            rate *= max(0.5, year_factor)  # Don't go below 50% of base rate
            
            # Add features
            temperature = np.random.normal(25, 5) + (month / 3)  # Seasonal variation
            rainfall = np.random.gamma(shape=2, scale=30) * (10 if month in [6,7,8,9] else 1)
            
            data.append({
                'date': date,
                'region': region,
                'deforestation_rate': max(0.01, rate),  # Ensure positive
                'temperature': temperature,
                'rainfall': rainfall,
                'population_density': np.random.uniform(50, 500),  # People per sq km
                'protected_area': np.random.choice([0, 1], p=[0.7, 0.3]),  # 30% chance
                'year': date.year,
                'month': date.month
            })
    
    return pd.DataFrame(data)

def prepare_prediction_data(df, forecast_years=5):
    """Prepare data for model training and future prediction"""
    # Create lag features
    df = df.sort_values(['region', 'date'])
    
    # Add lagged features
    for lag in [1, 2, 3, 12]:  # 1,2,3 month and 1 year lags
        df[f'deforestation_lag_{lag}'] = df.groupby('region')['deforestation_rate'].shift(lag)
    
    # Add rolling statistics
    df['rolling_mean_3m'] = df.groupby('region')['deforestation_rate'].transform(
        lambda x: x.rolling(window=3, min_periods=1).mean()
    )
    
    # Drop rows with missing values from lag features
    df = df.dropna()
    
    # Prepare features and target
    features = [
        'temperature', 'rainfall', 'population_density', 'protected_area',
        'year', 'month', 'deforestation_lag_1', 'deforestation_lag_2',
        'deforestation_lag_3', 'deforestation_lag_12', 'rolling_mean_3m'
    ]
    
    # Create region dummies
    for region in df['region'].unique():
        df[f'region_{region}'] = (df['region'] == region).astype(int)
        features.append(f'region_{region}')
    
    X = df[features]
    y = df['deforestation_rate']
    
    # Generate future dates for prediction
    if forecast_years > 0:
        last_date = df['date'].max()
        future_dates = pd.date_range(
            start=last_date + pd.DateOffset(months=1),
            periods=forecast_years*12,
            freq='M'
        )
        
        future_data = []
        for region in df['region'].unique():
            region_data = df[df['region'] == region].iloc[-12:].copy()  # Last year's data
            
            for i, date in enumerate(future_dates):
                # Use the same region's data as base
                base = region_data.iloc[i % 12].copy()
                base['date'] = date
                base['year'] = date.year
                base['month'] = date.month
                
                # Update lags (shift previous values)
                for lag in [1, 2, 3, 12]:
                    base[f'deforestation_lag_{lag}'] = region_data.iloc[-lag]['deforestation_rate'] if lag <= len(region_data) else np.nan
                
                future_data.append(base)
        
        future_df = pd.DataFrame(future_data)
        
        # For future data, we need to handle missing values
        for col in ['temperature', 'rainfall', 'population_density']:
            future_df[col] = future_df[col].fillna(future_df[col].median())
        
        future_df['rolling_mean_3m'] = future_df.groupby('region')['deforestation_lag_1'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )
        
        # Ensure all features are present
        for col in features:
            if col not in future_df.columns:
                future_df[col] = 0
        
        X_future = future_df[features]
        return X, y, X_future, future_df[['date', 'region']]
    
    return X, y, None, None

def train_model(X, y):
    """Train a Random Forest model"""
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    return model, r2, rmse

def predict_future(model, X_future):
    """Make future predictions"""
    return model.predict(X_future)

def save_model(model):
    """Save the trained model"""
    os.makedirs('models', exist_ok=True)
    joblib.dump(model, MODEL_PATH)

def load_saved_model():
    """Load a saved model if it exists"""
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None
