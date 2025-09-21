import numpy as np
import io
import os
from PIL import Image

class DiseaseDetector:
    def __init__(self):
        # Define plant disease classes
        # In a real application, you would use a trained model
        self.classes = {
            'apple': ['apple_healthy', 'apple_scab', 'apple_black_rot', 'apple_cedar_rust'],
            'blueberry': ['blueberry_healthy', 'blueberry_mummy_berry'],
            'cherry': ['cherry_healthy', 'cherry_powdery_mildew'],
            'corn': ['corn_healthy', 'corn_gray_leaf_spot', 'corn_common_rust', 'corn_northern_leaf_blight'],
            'grape': ['grape_healthy', 'grape_black_rot', 'grape_black_measles', 'grape_leaf_blight'],
            'peach': ['peach_healthy', 'peach_bacterial_spot'],
            'pepper': ['pepper_healthy', 'pepper_bacterial_spot'],
            'potato': ['potato_healthy', 'potato_early_blight', 'potato_late_blight'],
            'strawberry': ['strawberry_healthy', 'strawberry_leaf_scorch'],
            'tomato': ['tomato_healthy', 'tomato_bacterial_spot', 'tomato_early_blight', 'tomato_late_blight', 
                      'tomato_leaf_mold', 'tomato_septoria_leaf_spot', 'tomato_spider_mites', 'tomato_target_spot',
                      'tomato_mosaic_virus', 'tomato_yellow_leaf_curl_virus']
        }
        
        # Disease treatments and descriptions
        self.treatments = {
            'apple_scab': {
                'description': 'Apple scab is a fungal disease that affects apple trees, causing dark, scabby lesions on leaves and fruit.',
                'treatment': 'Apply fungicide early in the growing season. Remove infected leaves. Ensure good air circulation by proper pruning.'
            },
            'apple_black_rot': {
                'description': 'Black rot is a fungal disease affecting apple trees, causing leaf spots and fruit rot.',
                'treatment': 'Remove infected fruit and limbs. Apply fungicides during the growing season. Maintain tree health with proper pruning and fertilization.'
            },
            'apple_cedar_rust': {
                'description': 'Cedar apple rust is a fungal disease that requires both apple trees and cedar trees to complete its life cycle.',
                'treatment': 'Remove cedar trees within a radius of 1000 feet if possible. Apply fungicides in spring. Choose resistant apple varieties.'
            },
            'tomato_early_blight': {
                'description': 'Early blight is a fungal disease that affects tomato plants, causing dark spots with concentric rings on lower leaves.',
                'treatment': 'Remove infected leaves. Apply fungicide. Mulch around plants to prevent soil splash. Rotate crops.'
            },
            'tomato_late_blight': {
                'description': 'Late blight is a devastating disease caused by a fungus-like organism, affecting tomatoes and potatoes.',
                'treatment': 'Apply fungicide preventatively. Remove infected plants immediately. Ensure good air circulation. Plant resistant varieties.'
            }
            # Additional treatments would be defined here for other diseases
        }
    
    def preprocess_image(self, image_file):
        """
        Preprocess an uploaded image file for disease detection
        
        Args:
            image_file: The uploaded image file object
            
        Returns:
            Processed image data ready for the model
        """
        # Open the image file
        image = Image.open(image_file)
        
        # Resize to a standard size (224x224 is common for many models)
        image = image.resize((224, 224))
        
        # Convert to RGB if not already (handles PNG with alpha channel)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to numpy array and normalize
        img_array = np.array(image) / 255.0
        
        return img_array
    
    def predict(self, image_file, plant_type):
        """
        Predict the disease from an image
        
        Args:
            image_file: The uploaded image file
            plant_type: Type of plant (e.g., 'tomato', 'apple')
            
        Returns:
            A tuple of (disease_name, confidence, treatment_info)
        """
        # Preprocess the image
        processed_image = self.preprocess_image(image_file)
        
        # Since we don't have a real model, simulate disease detection
        # In a real application, you would use a trained deep learning model
        available_diseases = self.classes.get(plant_type, [])
        
        # Simulate classification by randomly selecting a disease and confidence
        # In a real application, this would come from model prediction
        np.random.seed(int.from_bytes(image_file.read(4), byteorder='big') % 100000)
        image_file.seek(0)  # Reset file pointer after reading
        
        # Weighted random choice to make 'healthy' more common
        weights = [0.4 if 'healthy' in disease else 0.6/(len(available_diseases)-1) for disease in available_diseases]
        disease_idx = np.random.choice(len(available_diseases), p=weights)
        detected_disease = available_diseases[disease_idx]
        
        # Generate a confidence score (higher for healthy, simulating real-world behavior)
        if 'healthy' in detected_disease:
            confidence = np.random.uniform(0.85, 0.98)
        else:
            confidence = np.random.uniform(0.70, 0.95)
        
        # Get treatment information if available
        treatment_info = self.treatments.get(detected_disease, {
            'description': f'This appears to be {detected_disease.replace("_", " ")}.',
            'treatment': 'Consult with a local agricultural extension for specific treatment recommendations.'
        })
        
        return detected_disease, confidence, treatment_info
    
    def get_common_diseases(self, plant_type):
        """
        Get list of common diseases for a plant type
        
        Args:
            plant_type: Type of plant
            
        Returns:
            List of common diseases for that plant
        """
        return self.classes.get(plant_type, ['No disease information available'])

# Create a singleton instance
disease_detector = DiseaseDetector()
