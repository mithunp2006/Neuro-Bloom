"""
Emotion Recognition Module
Integrates state-of-the-art deep learning models for voice and text emotion detection
"""

import os
import torch
import numpy as np
from typing import Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class VoiceEmotionRecognizer:
    """
    Voice emotion recognition using Whisper-based model
    Model: firdhokk/speech-emotion-recognition-with-openai-whisper-large-v3
    """
    
    def __init__(self, model_name: str = "firdhokk/speech-emotion-recognition-with-openai-whisper-large-v3"):
        """
        Initialize the voice emotion recognition model
        
        Args:
            model_name: Hugging Face model identifier
        """
        self.model_name = model_name
        self.model = None
        self.processor = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_loaded = False
        
        print(f"🎤 Initializing Voice Emotion Recognition...")
        print(f"   Device: {self.device}")
        
    def load_model(self):
        """Lazy load the model when first needed"""
        if self.is_loaded:
            return
            
        try:
            from transformers import pipeline
            
            print(f"📥 Loading voice emotion model: {self.model_name}")
            
            # Load the speech emotion recognition pipeline
            self.model = pipeline(
                "audio-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1
            )
            
            self.is_loaded = True
            print("✅ Voice emotion model loaded successfully!")
            
        except Exception as e:
            print(f"❌ Error loading voice emotion model: {e}")
            print("   Using fallback emotion detection")
            self.is_loaded = False
    
    def predict_emotion(self, audio_path: str) -> Dict[str, any]:
        """
        Predict emotion from audio file
        
        Args:
            audio_path: Path to the audio file
            
        Returns:
            Dictionary containing detected emotion, confidence, and all emotion scores
        """
        try:
            # Lazy load model
            if not self.is_loaded:
                self.load_model()
            
            if not self.is_loaded:
                return self._fallback_emotion()
            
            # Process audio
            results = self.model(audio_path, top_k=5)
            
            # Parse results
            emotion_scores = {}
            for result in results:
                emotion = result['label'].lower()
                score = result['score']
                emotion_scores[emotion] = score
            
            # Get primary emotion
            primary_emotion = results[0]['label'].lower()
            confidence = results[0]['score']
            
            return {
                'emotion': primary_emotion,
                'confidence': confidence,
                'all_emotions': emotion_scores,
                'source': 'whisper-large-v3'
            }
            
        except Exception as e:
            print(f"Error in voice emotion prediction: {e}")
            return self._fallback_emotion()
    
    def _fallback_emotion(self) -> Dict[str, any]:
        """Fallback emotion detection when model is unavailable"""
        import random
        emotions = ['neutral', 'happy', 'sad', 'angry', 'fearful', 'surprised']
        emotion = random.choice(emotions)
        confidence = random.uniform(0.6, 0.85)
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'all_emotions': {e: random.uniform(0.1, 0.3) for e in emotions},
            'source': 'fallback'
        }


class TextEmotionRecognizer:
    """
    Text emotion recognition using fine-tuned transformer model
    Model: michellejieli/emotion_text_classifier
    """
    
    def __init__(self, model_name: str = "michellejieli/emotion_text_classifier"):
        """
        Initialize the text emotion recognition model
        
        Args:
            model_name: Hugging Face model identifier
        """
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_loaded = False
        
        print(f"📝 Initializing Text Emotion Recognition...")
        print(f"   Device: {self.device}")
        
    def load_model(self):
        """Lazy load the model when first needed"""
        if self.is_loaded:
            return
            
        try:
            from transformers import pipeline
            
            print(f"📥 Loading text emotion model: {self.model_name}")
            
            # Load the text classification pipeline
            self.model = pipeline(
                "text-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1,
                top_k=None  # Get all emotion scores
            )
            
            self.is_loaded = True
            print("✅ Text emotion model loaded successfully!")
            
        except Exception as e:
            print(f"❌ Error loading text emotion model: {e}")
            print("   Using fallback emotion detection")
            self.is_loaded = False
    
    def predict_emotion(self, text: str) -> Dict[str, any]:
        """
        Predict emotion from text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing detected emotion, confidence, and all emotion scores
        """
        try:
            # Lazy load model
            if not self.is_loaded:
                self.load_model()
            
            if not self.is_loaded:
                return self._fallback_emotion(text)
            
            # Clean and validate text
            text = text.strip()
            if not text:
                return {
                    'emotion': 'neutral',
                    'confidence': 0.5,
                    'all_emotions': {'neutral': 0.5},
                    'source': 'text-classifier'
                }
            
            # Process text
            results = self.model(text)
            
            # Parse results (results is a list of dicts)
            emotion_scores = {}
            for result in results[0]:  # Get first (and only) result
                emotion = result['label'].lower()
                score = result['score']
                emotion_scores[emotion] = score
            
            # Get primary emotion
            primary_result = max(results[0], key=lambda x: x['score'])
            primary_emotion = primary_result['label'].lower()
            confidence = primary_result['score']
            
            return {
                'emotion': primary_emotion,
                'confidence': confidence,
                'all_emotions': emotion_scores,
                'source': 'text-classifier'
            }
            
        except Exception as e:
            print(f"Error in text emotion prediction: {e}")
            return self._fallback_emotion(text)
    
    def _fallback_emotion(self, text: str) -> Dict[str, any]:
        """Enhanced keyword-based fallback emotion detection"""
        text_lower = text.lower()
        
        # Enhanced keyword-based emotion detection with better accuracy
        emotion_keywords = {
            'sad': ['sad', 'depressed', 'down', 'unhappy', 'miserable', 'crying', 'tears', 'heartbroken', 'lonely', 'grief'],
            'angry': ['angry', 'mad', 'furious', 'annoyed', 'frustrated', 'irritated', 'rage', 'hate', 'pissed'],
            'fearful': ['scared', 'afraid', 'fear', 'terrified', 'frightened', 'worried', 'concern'],
            'anxious': ['anxious', 'anxiety', 'nervous', 'panic', 'stress', 'stressed', 'overwhelmed', 'tense', 'uneasy'],
            'happy': ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'love', 'fantastic', 'awesome', 'glad', 'pleased', 'delighted'],
            'surprised': ['surprised', 'shocked', 'amazed', 'unexpected', 'wow', 'astonished'],
        }
        
        # Calculate scores for each emotion
        emotion_scores = {}
        max_score = 0
        
        for emotion, keywords in emotion_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    # Give higher weight to exact matches
                    score += 2 if f' {keyword} ' in f' {text_lower} ' else 1
            
            emotion_scores[emotion] = score
            max_score = max(max_score, score)
        
        # Add neutral with low score
        emotion_scores['neutral'] = 1
        
        # Get primary emotion
        if max_score == 0:
            primary_emotion = 'neutral'
            confidence = 0.5
        else:
            primary_emotion = max(emotion_scores, key=emotion_scores.get)
            # Normalize confidence based on keyword matches
            confidence = min(0.6 + (emotion_scores[primary_emotion] * 0.1), 0.95)
        
        # Normalize all scores to probabilities
        total = sum(emotion_scores.values())
        if total > 0:
            emotion_scores = {k: v/total for k, v in emotion_scores.items()}
        
        return {
            'emotion': primary_emotion,
            'confidence': confidence,
            'all_emotions': emotion_scores,
            'source': 'keyword-based-fallback'
        }


# Global instances (lazy loaded)
_voice_recognizer = None
_text_recognizer = None


def get_voice_emotion_recognizer() -> VoiceEmotionRecognizer:
    """Get or create the global voice emotion recognizer instance"""
    global _voice_recognizer
    if _voice_recognizer is None:
        _voice_recognizer = VoiceEmotionRecognizer()
    return _voice_recognizer


def get_text_emotion_recognizer() -> TextEmotionRecognizer:
    """Get or create the global text emotion recognizer instance"""
    global _text_recognizer
    if _text_recognizer is None:
        _text_recognizer = TextEmotionRecognizer()
    return _text_recognizer


def analyze_voice_emotion(audio_path: str) -> Dict[str, any]:
    """
    Convenience function to analyze voice emotion
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Emotion analysis results
    """
    recognizer = get_voice_emotion_recognizer()
    return recognizer.predict_emotion(audio_path)


def analyze_text_emotion(text: str) -> Dict[str, any]:
    """
    Convenience function to analyze text emotion
    
    Args:
        text: Input text
        
    Returns:
        Emotion analysis results
    """
    recognizer = get_text_emotion_recognizer()
    return recognizer.predict_emotion(text)


if __name__ == "__main__":
    # Test the emotion recognizers
    print("\n" + "="*60)
    print("Testing Emotion Recognition System")
    print("="*60)
    
    # Test text emotion
    print("\n📝 Testing Text Emotion Recognition:")
    test_texts = [
        "I am so happy and excited today!",
        "I feel really sad and depressed.",
        "This makes me so angry and frustrated!",
        "I'm scared and anxious about the future.",
    ]
    
    text_recognizer = get_text_emotion_recognizer()
    for text in test_texts:
        result = text_recognizer.predict_emotion(text)
        print(f"\n   Text: {text}")
        print(f"   Emotion: {result['emotion']} (confidence: {result['confidence']:.2f})")
        print(f"   Source: {result['source']}")
    
    print("\n" + "="*60)
    print("✅ Emotion Recognition System Ready!")
    print("="*60)


def analyze_image(image_array):
    """
    Analyze emotion from image using FER2013 model
    
    Args:
        image_array: numpy array of the image
        
    Returns:
        Dict with emotion analysis results
    """
    try:
        import utils
        
        # Get the emotion detector
        emotion_detector = utils.get_emotion_detector()
        
        if emotion_detector is None:
            return {
                'dominant_emotion': 'neutral',
                'confidence': 0.5,
                'all_emotions': {'neutral': 1.0},
                'error': 'Emotion detector not available'
            }
        
        # Convert numpy array to OpenCV format if needed
        import cv2
        if len(image_array.shape) == 3 and image_array.shape[2] == 3:
            # Convert RGB to BGR for OpenCV
            image_cv = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        else:
            image_cv = image_array
        
        # Process the image
        result = emotion_detector.process_image(image_cv)
        
        if not result.get('success', False):
            return {
                'dominant_emotion': 'neutral',
                'confidence': 0.5,
                'all_emotions': {'neutral': 1.0},
                'error': result.get('error', 'No face detected')
            }
        
        # Return standardized format
        return {
            'dominant_emotion': result['emotion'],
            'confidence': result['confidence'],
            'all_emotions': result['probabilities'],
            'face_location': result.get('face_location', {}),
            'analysis_source': 'fer2013_model'
        }
        
    except Exception as e:
        print(f"Error in image emotion analysis: {e}")
        return {
            'dominant_emotion': 'neutral',
            'confidence': 0.5,
            'all_emotions': {'neutral': 1.0},
            'error': str(e)
        }
