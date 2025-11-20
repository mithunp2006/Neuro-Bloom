"""
Sentiment Analysis and Emotion Detection from Text and Voice
Integrates Hugging Face models for multi-modal emotion detection

Models:
1. michellejieli/emotion_text_classifier - Text emotion classification
2. firdhokk/speech-emotion-recognition-with-openai-whisper-large-v3 - Voice emotion from audio

This module provides emotion detection from:
- Text input (chat messages)
- Voice/audio input (speech)
- Combined multi-modal analysis
"""

from transformers import pipeline
import numpy as np
import warnings
warnings.filterwarnings('ignore')

class SentimentAnalyzer:
    """
    Multi-modal sentiment and emotion analysis
    Uses state-of-the-art Hugging Face models
    """
    
    def __init__(self):
        """Initialize text and voice emotion classifiers"""
        self.text_classifier = None
        self.voice_classifier = None
        self.text_model_loaded = False
        self.voice_model_loaded = False
        
        # Emotion mapping to standard labels
        self.emotion_map = {
            # Text model outputs (6 emotions)
            'sadness': 'sad',
            'joy': 'happy',
            'love': 'happy',
            'anger': 'angry',
            'fear': 'fearful',
            'surprise': 'surprise',
            
            # Voice model outputs (may differ)
            'happy': 'happy',
            'sad': 'sad',
            'angry': 'angry',
            'fear': 'fearful',
            'disgust': 'disgust',
            'neutral': 'neutral',
        }
    
    def load_text_model(self):
        """
        Load michellejieli/emotion_text_classifier model
        Detects 6 emotions: sadness, joy, love, anger, fear, surprise
        """
        if self.text_model_loaded:
            return True
        
        try:
            print("Loading text emotion classifier (michellejieli/emotion_text_classifier)...")
            self.text_classifier = pipeline(
                "text-classification",
                model="michellejieli/emotion_text_classifier",
                top_k=None  # Return all emotion scores
            )
            self.text_model_loaded = True
            print("✓ Text emotion classifier loaded")
            return True
        
        except Exception as e:
            print(f"⚠️  Error loading text emotion model: {e}")
            print("    Will use fallback emotion detection")
            return False
    
    def load_voice_model(self):
        """
        Load firdhokk/speech-emotion-recognition-with-openai-whisper-large-v3
        Detects emotions from speech audio using Whisper + emotion classifier
        """
        if self.voice_model_loaded:
            return True
        
        try:
            print("Loading voice emotion classifier (firdhokk/speech-emotion-recognition)...")
            self.voice_classifier = pipeline(
                "audio-classification",
                model="firdhokk/speech-emotion-recognition-with-openai-whisper-large-v3"
            )
            self.voice_model_loaded = True
            print("✓ Voice emotion classifier loaded")
            return True
        
        except Exception as e:
            print(f"⚠️  Error loading voice emotion model: {e}")
            print("    Will use fallback emotion detection")
            return False
    
    def analyze_text(self, text):
        """
        Analyze emotion from text using Hugging Face model
        
        Args:
            text (str): Text to analyze
            
        Returns:
            dict: {
                'emotion': str,          # Primary detected emotion
                'confidence': float,      # Confidence score (0-1)
                'all_emotions': dict,     # All emotion scores
                'source': 'text-ai'
            }
        """
        if not text or not text.strip():
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'all_emotions': {},
                'source': 'text-ai',
                'error': 'Empty text'
            }
        
        # Load model if not loaded
        if not self.text_model_loaded:
            self.load_text_model()
        
        # If model still not loaded, use fallback
        if not self.text_model_loaded or not self.text_classifier:
            return self._fallback_text_analysis(text)
        
        try:
            # Get emotion predictions
            results = self.text_classifier(text[:512])  # Limit to 512 chars
            
            # Parse results
            all_emotions = {}
            for result_list in results:
                for item in result_list:
                    emotion_label = item['label'].lower()
                    score = item['score']
                    
                    # Map to standard emotion labels
                    mapped_emotion = self.emotion_map.get(emotion_label, emotion_label)
                    
                    # Aggregate scores for same mapped emotion
                    if mapped_emotion in all_emotions:
                        all_emotions[mapped_emotion] = max(all_emotions[mapped_emotion], score)
                    else:
                        all_emotions[mapped_emotion] = score
            
            # Get primary emotion (highest score)
            primary_emotion = max(all_emotions, key=all_emotions.get)
            confidence = all_emotions[primary_emotion]
            
            return {
                'emotion': primary_emotion,
                'confidence': float(confidence),
                'all_emotions': {k: float(v) for k, v in all_emotions.items()},
                'source': 'text-ai',
                'model': 'michellejieli/emotion_text_classifier'
            }
        
        except Exception as e:
            print(f"Error in text emotion analysis: {e}")
            return self._fallback_text_analysis(text)
    
    def analyze_voice(self, audio_path):
        """
        Analyze emotion from voice/audio file
        
        Args:
            audio_path (str): Path to audio file (wav, mp3, etc.)
            
        Returns:
            dict: {
                'emotion': str,
                'confidence': float,
                'all_emotions': dict,
                'source': 'voice-ai'
            }
        """
        # Load model if not loaded
        if not self.voice_model_loaded:
            self.load_voice_model()
        
        # If model not loaded, return neutral
        if not self.voice_model_loaded or not self.voice_classifier:
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'all_emotions': {},
                'source': 'voice-ai',
                'error': 'Model not loaded'
            }
        
        try:
            # Analyze audio
            results = self.voice_classifier(audio_path)
            
            # Parse results
            all_emotions = {}
            for item in results:
                emotion_label = item['label'].lower()
                score = item['score']
                
                # Map to standard emotion
                mapped_emotion = self.emotion_map.get(emotion_label, emotion_label)
                
                if mapped_emotion in all_emotions:
                    all_emotions[mapped_emotion] = max(all_emotions[mapped_emotion], score)
                else:
                    all_emotions[mapped_emotion] = score
            
            # Get primary emotion
            primary_emotion = max(all_emotions, key=all_emotions.get)
            confidence = all_emotions[primary_emotion]
            
            return {
                'emotion': primary_emotion,
                'confidence': float(confidence),
                'all_emotions': {k: float(v) for k, v in all_emotions.items()},
                'source': 'voice-ai',
                'model': 'firdhokk/speech-emotion-recognition'
            }
        
        except Exception as e:
            print(f"Error in voice emotion analysis: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'all_emotions': {},
                'source': 'voice-ai',
                'error': str(e)
            }
    
    def analyze_multimodal(self, text=None, audio_path=None):
        """
        Combine text and voice emotion analysis for more accurate detection
        
        Args:
            text (str, optional): Text to analyze
            audio_path (str, optional): Audio file to analyze
            
        Returns:
            dict: Combined emotion analysis with fusion of both modalities
        """
        results = []
        
        # Analyze text if provided
        if text:
            text_result = self.analyze_text(text)
            if not text_result.get('error'):
                results.append(text_result)
        
        # Analyze voice if provided
        if audio_path:
            voice_result = self.analyze_voice(audio_path)
            if not voice_result.get('error'):
                results.append(voice_result)
        
        # If no results, return neutral
        if not results:
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'all_emotions': {},
                'source': 'multimodal',
                'error': 'No valid inputs'
            }
        
        # If only one modality, return it
        if len(results) == 1:
            results[0]['source'] = 'multimodal'
            return results[0]
        
        # Combine both modalities with weighted average
        combined_emotions = {}
        
        for result in results:
            weight = result['confidence']  # Weight by confidence
            for emotion, score in result['all_emotions'].items():
                if emotion in combined_emotions:
                    combined_emotions[emotion] += score * weight
                else:
                    combined_emotions[emotion] = score * weight
        
        # Normalize scores
        total = sum(combined_emotions.values())
        if total > 0:
            combined_emotions = {k: v/total for k, v in combined_emotions.items()}
        
        # Get primary emotion
        primary_emotion = max(combined_emotions, key=combined_emotions.get)
        confidence = combined_emotions[primary_emotion]
        
        return {
            'emotion': primary_emotion,
            'confidence': float(confidence),
            'all_emotions': {k: float(v) for k, v in combined_emotions.items()},
            'source': 'multimodal',
            'modalities': [r['source'] for r in results],
            'models': [r.get('model', 'unknown') for r in results]
        }
    
    def _fallback_text_analysis(self, text):
        """
        Simple keyword-based fallback if AI model fails
        """
        text_lower = text.lower()
        
        # Keyword-based emotion detection
        emotions_keywords = {
            'happy': ['happy', 'joy', 'excited', 'great', 'wonderful', 'love', 'amazing', 'excellent'],
            'sad': ['sad', 'depressed', 'down', 'unhappy', 'crying', 'tears', 'miserable'],
            'angry': ['angry', 'mad', 'furious', 'frustrated', 'annoyed', 'irritated'],
            'fearful': ['scared', 'afraid', 'fear', 'anxious', 'worried', 'nervous', 'panic'],
            'surprise': ['surprised', 'shocked', 'unexpected', 'wow', 'amazing'],
        }
        
        scores = {}
        for emotion, keywords in emotions_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[emotion] = score
        
        if scores:
            primary = max(scores, key=scores.get)
            max_score = scores[primary]
            total = sum(scores.values())
            
            return {
                'emotion': primary,
                'confidence': float(max_score / total),
                'all_emotions': {k: float(v/total) for k, v in scores.items()},
                'source': 'text-fallback',
                'model': 'keyword-based'
            }
        
        return {
            'emotion': 'neutral',
            'confidence': 0.5,
            'all_emotions': {'neutral': 0.5},
            'source': 'text-fallback',
            'model': 'keyword-based'
        }


# Global instance
_analyzer = None

def get_analyzer():
    """Get global sentiment analyzer instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentAnalyzer()
    return _analyzer


# Convenience functions
def analyze_text_emotion(text):
    """Analyze emotion from text"""
    return get_analyzer().analyze_text(text)

def analyze_voice_emotion(audio_path):
    """Analyze emotion from voice/audio"""
    return get_analyzer().analyze_voice(audio_path)

def analyze_combined_emotion(text=None, audio_path=None):
    """Analyze emotion from text and/or voice combined"""
    return get_analyzer().analyze_multimodal(text, audio_path)
