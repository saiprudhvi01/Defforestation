import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib
import os

class AfforestationPredictor:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.features = [
            'soil_fertility', 'rainfall', 'temperature', 'elevation',
            'slope', 'existing_vegetation', 'population_density', 'distance_to_water'
        ]
        self.model_path = 'models/afforestation_model.joblib'
        
    def generate_sample_data(self, regions):
        """Generate synthetic data for demonstration"""
        np.random.seed(42)
        data = []
        
        for region in regions:
            for year in range(2010, 2024):
                base_values = {
                    'region': region,
                    'year': year,
                    'soil_fertility': np.random.uniform(0.3, 0.9),
                    'rainfall': np.random.normal(1500, 300),
                    'temperature': np.random.normal(25, 5),
                    'elevation': np.random.uniform(100, 2000),
                    'slope': np.random.uniform(0, 30),
                    'existing_vegetation': np.random.uniform(0.1, 0.8),
                    'population_density': np.random.uniform(50, 1000),
                    'distance_to_water': np.random.uniform(0.1, 20),
                }
                
                # Calculate target variable (suitability score 0-1)
                base_values['suitability_score'] = self._calculate_suitability(base_values)
                data.append(base_values)
                
        return pd.DataFrame(data)
    
    def _calculate_suitability(self, features):
        """Calculate a synthetic suitability score"""
        score = 0.0
        
        # Higher rainfall is better (0-1 scale)
        score += 0.3 * min(1, features['rainfall'] / 2000)
        
        # Moderate temperature is best (20-30°C)
        temp_score = 1 - abs(features['temperature'] - 25) / 15
        score += 0.2 * max(0, temp_score)
        
        # Higher soil fertility is better
        score += 0.2 * features['soil_fertility']
        
        # Some existing vegetation is good
        score += 0.1 * features['existing_vegetation']
        
        # Closer to water is better
        score += 0.1 * (1 - min(1, features['distance_to_water'] / 20))
        
        # Lower population density is better
        score += 0.1 * (1 - min(1, features['population_density'] / 1000))
        
        return min(1, max(0, score))
    
    def train_model(self, data):
        """Train the prediction model"""
        X = data[self.features]
        y = data['suitability_score']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        print(f"Model trained with MSE: {mse:.4f}")
        
        # Save the model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
        
        return mse
    
    def predict_suitability(self, region_data):
        """Predict suitability for new data"""
        if not os.path.exists(self.model_path):
            raise Exception("Model not trained. Please train the model first.")
            
        self.model = joblib.load(self.model_path)
        
        # Create a copy of input data and filter only the features used in training
        input_data = {}
        for feature in self.features:
            if feature not in region_data:
                raise ValueError(f"Missing required feature: {feature}")
            input_data[feature] = region_data[feature]
        
        # Prepare input data with only the features used during training
        X = pd.DataFrame([input_data], columns=self.features)
        
        # Predict and return score (0-1)
        return float(self.model.predict(X)[0])
    
    def generate_future_predictions(self, region, years=5):
        """Generate predictions for future years"""
        predictions = []
        current_year = 2023
        
        # Generate base data for the region with all required features
        base_data = {
            'soil_fertility': np.random.uniform(0.3, 0.9),
            'elevation': np.random.uniform(100, 2000),
            'slope': np.random.uniform(0, 30),
            'existing_vegetation': 0.3,  # Start with some existing vegetation
            'population_density': np.random.uniform(50, 1000),
            'distance_to_water': np.random.uniform(0.1, 20),
            'rainfall': np.random.normal(1500, 300),  # Add missing features
            'temperature': np.random.normal(25, 5),   # Add missing features
        }
        
        for year in range(current_year, current_year + years + 1):
            # Simulate some changes over time
            year_data = base_data.copy()
            year_data['year'] = year
            year_data['rainfall'] = np.random.normal(1500, 300) * (1 + 0.01 * (year - current_year))  # Slight increase
            year_data['temperature'] = np.random.normal(25, 5) + 0.1 * (year - current_year)  # Gradual warming
            
            # Predict suitability
            score = self.predict_suitability(year_data)
            
            # Store prediction
            predictions.append({
                'year': year,
                'suitability_score': score,
                'predicted_trees': int(1000 * score),  # Scale to number of trees
                'co2_sequestration': int(1000 * score * 21.8)  # kg CO2 per year
            })
            
            # Update base data based on predictions (positive feedback loop)
            base_data['existing_vegetation'] = min(0.9, base_data['existing_vegetation'] + 0.05)
            
        return pd.DataFrame(predictions)
