import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# This is a simple crop recommendation model based on soil and climate data
class CropRecommender:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.crops = [
            'rice', 'maize', 'chickpea', 'kidneybeans', 'pigeonpeas',
            'mothbeans', 'mungbean', 'blackgram', 'lentil', 'pomegranate',
            'banana', 'mango', 'grapes', 'watermelon', 'muskmelon', 'apple',
            'orange', 'papaya', 'coconut', 'cotton', 'jute', 'coffee'
        ]
        # Soil type mapping for internal use
        self.soil_types = {
            'loamy': 0,
            'clay': 1,
            'sandy': 2,
            'peaty': 3,
            'chalky': 4,
            'silty': 5
        }
        self._train_model()
    
    def _train_model(self):
        """
        Train a simple RandomForest model for crop recommendation.
        In a real application, this would use a pre-trained model loaded from a file.
        For demonstration, we'll create a simplified model.
        """
        # Create a simple model with placeholder data
        # In a real application, you would load the model from a file
        
        # New feature data format: soil_type_idx, moisture, temperature, ph
        # These are artificial values for demonstration
        X = np.array([
            # Rice - prefers loamy soil, high moisture
            [0, 70, 25, 6.5],  # Loamy soil
            [0, 75, 26, 6.8],
            [0, 65, 24, 6.2],
            
            # Maize - adapts to various soils but prefers loamy or silty
            [0, 60, 22, 6.5],  # Loamy soil
            [5, 65, 23, 6.3],  # Silty soil
            [0, 55, 21, 6.7],
            
            # Chickpea - prefers well-drained soil
            [2, 40, 20, 7.5],  # Sandy soil
            [2, 45, 22, 7.8],
            [0, 35, 18, 7.3],  # Loamy soil
            
            # Apple - prefers loamy well-drained soil
            [0, 50, 15, 6.0],  # Loamy soil
            [0, 55, 16, 6.2],
            [2, 45, 14, 5.8],  # Sandy soil
            
            # Various crops in different soil conditions
            [1, 60, 23, 7.0],  # Clay soil - good for rice, some vegetables
            [3, 70, 19, 5.5],  # Peaty soil - good for root vegetables
            [4, 45, 21, 7.8],  # Chalky soil - good for some fruits, lavender
            [5, 55, 22, 6.8],  # Silty soil - good for many vegetables
            [0, 65, 24, 6.9],  # Loamy soil - versatile
            [2, 40, 26, 7.1],  # Sandy soil - good for root vegetables, strawberries
            [1, 75, 23, 6.7],  # Clay soil - good for fruit trees
            [5, 50, 20, 6.6],  # Silty soil
            [3, 65, 18, 5.4],  # Peaty soil
            [4, 35, 24, 7.9]   # Chalky soil
        ])
        
        # Labels - matching the order in self.crops list (simplified for demo)
        y = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2, 15, 15, 15, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
        
        # Scale the features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train a random forest classifier
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_scaled, y)
    
    def predict_from_soil_params(self, soil_type, moisture, temperature, ph):
        """
        Predict the recommended crop based on soil type, moisture, temperature and pH.
        
        Args:
            soil_type: Type of soil (string: 'loamy', 'clay', 'sandy', etc.)
            moisture: Soil moisture percentage
            temperature: Temperature in Celsius
            ph: pH value of soil
            
        Returns:
            A tuple of (recommended crop name, probability)
        """
        # Convert soil type to index using the mapping
        soil_type_idx = self.soil_types.get(soil_type.lower(), 0)  # Default to loamy if unknown
        
        # Convert inputs to numpy array and reshape
        features = np.array([[soil_type_idx, moisture, temperature, ph]])
        
        # Scale the features
        features_scaled = self.scaler.transform(features)
        
        # Predict crop and probability
        crop_idx = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]
        probability = probabilities[crop_idx]
        
        # Convert probability to percentage
        probability_percentage = round(probability * 100, 1)
        
        return self.crops[crop_idx], probability_percentage
    
    def predict(self, n, p, k, temperature, humidity, ph, rainfall):
        """
        Legacy method for backward compatibility.
        Predict the recommended crop based on input parameters.
        
        Args:
            n: Nitrogen content in soil (kg/ha)
            p: Phosphorus content in soil (kg/ha)
            k: Potassium content in soil (kg/ha)
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            ph: pH value of soil
            rainfall: Rainfall in mm
            
        Returns:
            A tuple of (recommended crop name, probability)
        """
        # For simplicity, map the old parameters to the new model
        # This is a simplistic mapping just for demo purposes
        soil_type_idx = 0  # Default to loamy
        moisture = humidity * 0.8  # Simple conversion from humidity
        
        # Use a simplified approach for the prediction
        features = np.array([[soil_type_idx, moisture, temperature, ph]])
        features_scaled = self.scaler.transform(features)
        
        crop_idx = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]
        probability = probabilities[crop_idx]
        
        # Convert probability to percentage
        probability_percentage = round(probability * 100, 1)
        
        return self.crops[crop_idx], probability_percentage
    
    def get_crop_details(self, crop_name):
        """
        Get details about a specific crop.
        
        Args:
            crop_name: Name of the crop
            
        Returns:
            A dictionary with crop details
        """
        crop_details = {
            'rice': {
                'description': 'Rice is a cereal grain and one of the most important staple foods for a large part of the world\'s human population.',
                'optimal_conditions': 'Requires warm and humid climate, abundant water supply, and flat land.',
                'growth_period': '3-6 months',
                'water_needs': 'High',
                'common_diseases': 'Rice blast, Rice blight, Brown spot'
            },
            'maize': {
                'description': 'Maize (corn) is a cereal grain first domesticated by indigenous peoples in southern Mexico.',
                'optimal_conditions': 'Warm weather, fertile soil, and moderate rainfall.',
                'growth_period': '3-5 months',
                'water_needs': 'Medium',
                'common_diseases': 'Corn smut, Leaf rust, Southern leaf blight'
            },
            'chickpea': {
                'description': 'Chickpea is a legume of the family Fabaceae, high in protein.',
                'optimal_conditions': 'Cool, dry climate with well-drained soil.',
                'growth_period': '3-4 months',
                'water_needs': 'Low to Medium',
                'common_diseases': 'Ascochyta blight, Fusarium wilt, Root rot'
            },
            # Add more crops as needed
        }
        
        # Return details if available, otherwise a generic response
        return crop_details.get(crop_name, {
            'description': f'{crop_name.capitalize()} is a crop that can be grown in suitable conditions.',
            'optimal_conditions': 'Check with local agricultural extension for specific recommendations.',
            'growth_period': 'Varies by variety and conditions',
            'water_needs': 'Moderate',
            'common_diseases': 'Various pests and diseases can affect this crop'
        })

# Create a singleton instance
crop_recommender = CropRecommender()
