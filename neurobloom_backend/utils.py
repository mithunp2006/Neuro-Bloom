"""
Utility Functions for Emotion Detection
Uses pretrained Big-Xception FER2013 model from face_classification repo
Model: fer2013_big_XCEPTION.54-0.66.hdf5 (66% accuracy on FER2013)
Reference: https://github.com/oarriaga/face_classification
"""

import cv2
import numpy as np
from tensorflow.keras.models import load_model
import base64
from io import BytesIO
from PIL import Image
import os

# Emotion labels for FER2013 model (same order as training)
EMOTION_LABELS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

# Face cascade for detection - using more robust frontal face classifier
FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

class EmotionDetector:
    """Emotion detector using pretrained Big-Xception model from face_classification repo"""
    
    def __init__(self, model_path='models/fer2013_big_XCEPTION.hdf5'):
        """
        Initialize emotion detector with Big-Xception model
        
        Args:
            model_path: Path to pretrained model file (default: Big-Xception 66% accuracy)
        """
        self.model_path = model_path
        self.model = None
        self.labels = EMOTION_LABELS
        self.input_shape = (64, 64)  # Big-Xception uses 64x64 input
        
    def load_model(self):
        """Load the pretrained emotion detection model"""
        if self.model is None:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found at {self.model_path}")
            
            print(f"Loading emotion detection model from {self.model_path}...")
            # Load model without optimizer (fixes 'lr' parameter issue)
            self.model = load_model(self.model_path, compile=False)
            print("✓ Model loaded successfully")
        
        return self.model
    
    def detect_faces(self, image):
        """
        Detect faces in image using Haar Cascade
        
        Args:
            image: OpenCV image (BGR format)
            
        Returns:
            List of face coordinates (x, y, w, h)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = FACE_CASCADE.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        return faces
    
    def preprocess_face(self, face_img):
        """
        Preprocess face image for model prediction
        
        Args:
            face_img: Face region (OpenCV image)
            
        Returns:
            Preprocessed face ready for prediction
        """
        # Convert to grayscale
        gray_face = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        
        # Resize to 64x64 (Mini-Xception input size)
        resized_face = cv2.resize(gray_face, (64, 64))
        
        # Normalize pixel values
        normalized_face = resized_face / 255.0
        
        # Reshape for model input (batch_size, height, width, channels)
        preprocessed = normalized_face.reshape(1, 64, 64, 1)
        
        return preprocessed
    
    def predict_emotion(self, face_img):
        """
        Predict emotion from face image
        
        Args:
            face_img: Face region (OpenCV image)
            
        Returns:
            Dictionary with emotion and probabilities
        """
        if self.model is None:
            self.load_model()
        
        # Preprocess face
        preprocessed = self.preprocess_face(face_img)
        
        # Predict
        predictions = self.model.predict(preprocessed, verbose=0)[0]
        
        # Get emotion with highest probability
        emotion_idx = np.argmax(predictions)
        emotion = self.labels[emotion_idx]
        confidence = float(predictions[emotion_idx])
        
        # Create probability dictionary
        probabilities = {
            label: float(prob) 
            for label, prob in zip(self.labels, predictions)
        }
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'probabilities': probabilities
        }
    
    def process_image(self, image):
        """
        Process image and detect emotion
        
        Args:
            image: OpenCV image (BGR format)
            
        Returns:
            Dictionary with emotion results or error
        """
        # Detect faces
        faces = self.detect_faces(image)
        
        if len(faces) == 0:
            return {
                'success': False,
                'error': 'No face detected in image'
            }
        
        # Use first detected face
        x, y, w, h = faces[0]
        face_img = image[y:y+h, x:x+w]
        
        # Predict emotion
        result = self.predict_emotion(face_img)
        result['success'] = True
        result['face_location'] = {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)}
        
        return result
    
    def process_base64_image(self, base64_string):
        """
        Process base64 encoded image
        
        Args:
            base64_string: Base64 encoded image string
            
        Returns:
            Dictionary with emotion results
        """
        try:
            # Remove data URL prefix if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode base64 to image
            img_data = base64.b64decode(base64_string)
            img = Image.open(BytesIO(img_data))
            
            # Convert PIL to OpenCV format
            img_array = np.array(img)
            
            # Convert RGB to BGR (OpenCV format)
            if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            else:
                img_cv = img_array
            
            # Process image
            return self.process_image(img_cv)
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error processing image: {str(e)}'
            }


# Global detector instance
_detector = None

def get_emotion_detector():
    """Get or create global emotion detector instance"""
    global _detector
    if _detector is None:
        _detector = EmotionDetector()
        _detector.load_model()
    return _detector
