import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

# Sample data for demonstration (replace with actual data loading)
SAMPLE_DATA = {
    'year': list(range(2000, 2023)),
    'deforestation_rate': [
        2.1, 2.0, 2.3, 2.5, 2.7, 2.9, 3.1, 3.0, 2.8, 2.6, 
        2.4, 2.2, 2.3, 2.1, 2.0, 1.9, 1.8, 1.7, 1.6, 1.5, 1.4, 1.3, 1.2
    ],
    'forest_cover': [
        63.7, 63.4, 63.0, 62.6, 62.1, 61.7, 61.2, 60.8, 60.5, 60.2,
        60.0, 59.8, 59.5, 59.3, 59.1, 59.0, 58.9, 58.8, 58.7, 58.6, 58.5, 58.4, 58.3
    ],
    'rainfall': [
        1200, 1180, 1190, 1170, 1160, 1150, 1140, 1130, 1120, 1110,
        1100, 1090, 1080, 1070, 1060, 1050, 1040, 1030, 1020, 1010, 1000, 990, 980
    ]
}

def load_data():
    """
    Load and return the deforestation dataset.
    Returns a pandas DataFrame with the data.
    """
    try:
        # Try to load from CSV if exists
        if os.path.exists('data/deforestation_data.csv'):
            df = pd.read_csv('data/deforestation_data.csv')
        else:
            # Create sample data if file doesn't exist
            df = pd.DataFrame(SAMPLE_DATA)
            os.makedirs('data', exist_ok=True)
            df.to_csv('data/deforestation_data.csv', index=False)
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame(SAMPLE_DATA)

def prepare_data(df, forecast_years=5):
    """
    Prepare data for model training and prediction.
    
    Args:
        df: Input DataFrame with historical data
        forecast_years: Number of years to forecast
        
    Returns:
        X: Features for training
        y: Target variable
        X_future: Features for future prediction
    """
    # Create lag features
    df['deforestation_lag1'] = df['deforestation_rate'].shift(1)
    df['deforestation_lag2'] = df['deforestation_rate'].shift(2)
    
    # Create rolling statistics
    df['rolling_mean'] = df['deforestation_rate'].rolling(window=3).mean()
    df['rolling_std'] = df['deforestation_rate'].rolling(window=3).std()
    
    # Drop rows with NaN values
    df = df.dropna()
    
    # Prepare features and target
    X = df[['year', 'deforestation_lag1', 'deforestation_lag2', 
            'rolling_mean', 'rolling_std', 'rainfall']]
    y = df['deforestation_rate']
    
    # Create future data for prediction
    last_year = df['year'].max()
    future_years = range(last_year + 1, last_year + forecast_years + 1)
    
    # Create future DataFrame with lag features (using last known values)
    X_future = pd.DataFrame({
        'year': future_years,
        'deforestation_lag1': [df['deforestation_rate'].iloc[-1]] * len(future_years),
        'deforestation_lag2': [df['deforestation_rate'].iloc[-2]] * len(future_years),
        'rolling_mean': [df['rolling_mean'].iloc[-1]] * len(future_years),
        'rolling_std': [df['rolling_std'].iloc[-1]] * len(future_years),
        'rainfall': [df['rainfall'].iloc[-1] * 0.98**i for i in range(1, len(future_years)+1)]
    })
    
    return X, y, X_future

def train_model(X, y):
    """
    Train a Random Forest regression model.
    
    Args:
        X: Features for training
        y: Target variable
        
    Returns:
        model: Trained model
        score: Model R2 score
    """
    # Split data into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Initialize and train the model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Calculate model score
    score = model.score(X_test, y_test)
    
    return model, score

def predict_future(model, X_future):
    """
    Make predictions for future years.
    
    Args:
        model: Trained model
        X_future: Features for future prediction
        
    Returns:
        predictions: Array of predicted deforestation rates
    """
    return model.predict(X_future)

def save_model(model, filename='model/random_forest_model.joblib'):
    """Save the trained model to a file."""
    os.makedirs('model', exist_ok=True)
    joblib.dump(model, filename)

def load_saved_model(filename='model/random_forest_model.joblib'):
    """Load a saved model from file."""
    if os.path.exists(filename):
        return joblib.load(filename)
    return None
