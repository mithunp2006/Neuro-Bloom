"""
Empathetic Response Generator
Implements the 5-step therapeutic response strategy for mental health support
"""

import random
from typing import Dict, List, Tuple


class EmpatheticResponseGenerator:
    """
    Generates empathetic, supportive, and therapeutic responses based on detected emotions
    
    5-Step Strategy:
    1. Acknowledge & Empathize
    2. Invite Expression
    3. Offer Gentle Support or Perspective
    4. Suggest a Calming Action (Micro-intervention)
    5. End with Reassurance or Continuation
    """
    
    def __init__(self):
        """Initialize the empathetic response generator with emotion-specific strategies"""
        
        # Step 1: Acknowledgment & Empathy templates
        self.acknowledgments = {
            'sad': [
                "It sounds like you're feeling really down right now, and that's completely okay.",
                "I can sense the sadness in your words, and I'm here to listen.",
                "It's clear you're going through something heavy, and your feelings are valid.",
                "Feeling sad is a natural response, and I want you to know you're not alone.",
            ],
            'happy': [
                "I can feel the positive energy in your words, and it's wonderful!",
                "It's beautiful to see you feeling happy and uplifted.",
                "Your joy is evident, and that's truly something to celebrate.",
                "I'm so glad to hear you're feeling good right now!",
            ],
            'angry': [
                "I can sense the frustration and anger you're feeling, and it's completely understandable.",
                "Your anger is valid, and it's important to acknowledge these strong feelings.",
                "It sounds like something has really upset you, and that's okay to feel.",
                "I hear the intensity in your words, and anger is a natural human emotion.",
            ],
            'fearful': [
                "I can sense the fear and anxiety you're experiencing, and that must be difficult.",
                "Feeling scared is completely valid, and I'm here to support you through this.",
                "Your concerns are important, and fear is your mind trying to protect you.",
                "I understand that you're feeling anxious, and these feelings deserve attention.",
            ],
            'anxious': [
                "I can feel the anxiety weighing on you, and that must be overwhelming.",
                "Your nervousness is completely understandable, and I'm here with you.",
                "Anxiety can feel all-consuming, and I want you to know your feelings matter.",
                "I sense the worry in your words, and it's okay to feel this way.",
            ],
            'surprised': [
                "That sounds like quite a surprise! It's natural to feel caught off guard.",
                "Unexpected events can be overwhelming, and your reaction is perfectly normal.",
                "I can sense the surprise in your words, and that's a lot to process.",
                "Being surprised can be disorienting, and it's okay to take time to adjust.",
            ],
            'neutral': [
                "I'm here to listen to whatever is on your mind.",
                "Thank you for sharing with me. I'm here to support you.",
                "I appreciate you opening up. Let's explore what you're feeling.",
                "I'm listening, and your thoughts and feelings matter.",
            ],
            'disgust': [
                "I can sense that something has really bothered you, and that's understandable.",
                "Your feelings of discomfort are valid, and it's important to acknowledge them.",
                "It's clear something doesn't sit right with you, and that's a natural response.",
            ],
        }
        
        # Step 2: Invitation to Express More
        self.invitations = {
            'sad': [
                "Would you like to talk more about what's been weighing on your heart?",
                "What's been making you feel this way? I'm here to listen without judgment.",
                "Can you tell me more about what's behind these feelings?",
                "I'd love to understand better—what's been going on?",
            ],
            'happy': [
                "What's bringing you this joy? I'd love to hear more!",
                "Tell me more about what's making you feel so good!",
                "What happened that's lifted your spirits?",
                "I'd love to celebrate with you—what's the story?",
            ],
            'angry': [
                "Would you like to share more about what triggered these feelings?",
                "What happened that made you feel this way? I'm here to listen.",
                "Can you tell me more about the situation that's frustrating you?",
                "I'm here to hear you out—what's been happening?",
            ],
            'fearful': [
                "Would you like to talk about what's causing these worried feelings?",
                "What specifically is making you feel scared? Let's explore it together.",
                "Can you share more about what's troubling you?",
                "What's been on your mind that's causing this anxiety?",
            ],
            'anxious': [
                "What's been causing you to feel anxious? I'm here to listen.",
                "Can you tell me more about what's making you feel this way?",
                "Would you like to share what's been worrying you?",
                "What thoughts have been running through your mind?",
            ],
            'surprised': [
                "How are you processing this unexpected situation?",
                "What happened that caught you off guard?",
                "Would you like to talk about what surprised you?",
            ],
            'neutral': [
                "What's on your mind today?",
                "How have you been feeling lately?",
                "Is there anything you'd like to talk about?",
                "What brings you here today?",
            ],
            'disgust': [
                "What specifically is bothering you about this?",
                "Would you like to talk more about what's troubling you?",
            ],
        }
        
        # Step 3: Gentle Support & Perspective
        self.support = {
            'sad': [
                "Sometimes sharing what's on your mind can lighten the load, even just a little.",
                "Remember that these feelings, while painful, are temporary. Brighter days will come.",
                "It's brave of you to acknowledge these feelings rather than pushing them away.",
                "You're being incredibly strong by reaching out and expressing yourself.",
            ],
            'happy': [
                "It's wonderful that you're experiencing this positivity—savor these moments!",
                "Your happiness is important, and it's great that you're recognizing it.",
                "These positive feelings are a gift—let yourself fully enjoy them.",
            ],
            'angry': [
                "Anger often shows us what matters to us and where boundaries need to be set.",
                "Your feelings are trying to tell you something important—let's honor that.",
                "It's healthy to acknowledge anger rather than suppress it. You're doing the right thing.",
            ],
            'fearful': [
                "Fear can feel overwhelming, but you've already taken a brave step by acknowledging it.",
                "Anxiety is your brain's way of trying to protect you, even if it feels uncomfortable.",
                "Many people face similar fears, and there are ways to work through them together.",
                "You're stronger than you know, and these feelings don't define you.",
            ],
            'anxious': [
                "Anxiety is challenging, but you're already taking positive steps by talking about it.",
                "Remember, these worried thoughts are just thoughts—they're not facts.",
                "You've gotten through difficult moments before, and you can do it again.",
            ],
            'surprised': [
                "Give yourself time to process this—there's no rush to have it all figured out.",
                "Unexpected situations can lead to growth and new perspectives.",
            ],
            'neutral': [
                "Whatever you're feeling is valid, and I'm here to support you.",
                "Taking time to check in with yourself is an important practice.",
            ],
            'disgust': [
                "Your emotional response is telling you something important about your values.",
                "It's okay to have strong reactions to things that don't align with your beliefs.",
            ],
        }
        
        # Step 4: Calming Actions (Micro-interventions)
        self.calming_actions = {
            'sad': [
                "Try taking a few slow, deep breaths—breathe in for 4 counts, hold for 4, out for 4.",
                "Consider journaling your feelings—sometimes writing them down helps process them.",
                "Put on some calming music or a comforting playlist that speaks to you.",
                "Take a gentle walk, even just around your room—movement can shift energy.",
                "Reach out to someone you trust for a conversation or a hug.",
            ],
            'happy': [
                "Capture this moment—write down what's making you happy to revisit later!",
                "Share your joy with someone you care about—happiness multiplies when shared.",
                "Take a moment to really savor this feeling and be present with it.",
            ],
            'angry': [
                "Try taking 5 slow, deep breaths to help calm your nervous system.",
                "If possible, step away from the situation briefly to give yourself space.",
                "Try physical activity like a quick walk or some stretching to release tension.",
                "Write down what's making you angry—getting it out can help process it.",
                "Practice progressive muscle relaxation—tense and release each muscle group.",
            ],
            'fearful': [
                "Practice the 5-4-3-2-1 grounding technique: name 5 things you see, 4 you feel, 3 you hear, 2 you smell, 1 you taste.",
                "Try box breathing: breathe in for 4 counts, hold for 4, out for 4, hold for 4.",
                "Place your hand on your heart and take slow, deep breaths.",
                "Listen to a guided meditation for anxiety—I can recommend some calming ones.",
                "Do a gentle body scan meditation to reconnect with the present moment.",
            ],
            'anxious': [
                "Try the 4-7-8 breathing technique: inhale for 4, hold for 7, exhale for 8.",
                "Ground yourself by naming things around you—it brings you back to the present.",
                "Try progressive muscle relaxation to release physical tension.",
                "Listen to calming music or nature sounds to soothe your nervous system.",
                "Take a short mindfulness break—even 2 minutes can help reset.",
            ],
            'surprised': [
                "Take a moment to breathe and let the initial shock settle.",
                "Write down your immediate thoughts and feelings about this situation.",
            ],
            'neutral': [
                "Consider doing a quick check-in with your body and mind—how do you truly feel?",
                "Try a short breathing exercise to center yourself.",
            ],
            'disgust': [
                "Take a few deep breaths and create some distance from what's bothering you.",
                "Engage with something positive or uplifting to shift your focus.",
            ],
        }
        
        # Step 5: Reassurance & Continuation
        self.reassurances = {
            'sad': [
                "I'm here for you, whenever you need to talk. You don't have to go through this alone.",
                "Remember, it's okay to not be okay. I'm here to support you through this.",
                "You're taking positive steps by reaching out. I'm here anytime you need me.",
                "Your feelings are valid, and I'm here to listen without judgment.",
            ],
            'happy': [
                "I'm so glad you're feeling good! Feel free to share more anytime.",
                "Your positive energy is wonderful—I'm here whenever you want to talk!",
                "Keep embracing this joy! I'm always here if you need support.",
            ],
            'angry': [
                "I'm here for you as you work through these feelings. You're not alone in this.",
                "Your emotions are valid. I'm here whenever you need to talk more.",
                "Processing anger is important, and I'm here to support you through it.",
            ],
            'fearful': [
                "I'm here with you through this. You don't have to face these fears alone.",
                "You're being incredibly brave. I'm here whenever you need support.",
                "These feelings will pass, and I'm here to help you through them.",
                "Remember, you're safe right now, and I'm here for you.",
            ],
            'anxious': [
                "I'm here for you, and we can work through this together.",
                "You're not alone in this. I'm here whenever you need to talk.",
                "Remember to be gentle with yourself. I'm here to support you.",
            ],
            'surprised': [
                "Take all the time you need to process. I'm here if you want to talk more.",
                "I'm here to help you make sense of this whenever you're ready.",
            ],
            'neutral': [
                "I'm here for you, whatever comes up. Feel free to share anytime.",
                "Remember, I'm always here if you need someone to talk to.",
            ],
            'disgust': [
                "I'm here if you need to talk more about this. Your feelings matter.",
                "You have every right to feel this way. I'm here to support you.",
            ],
        }
    
    def generate_response(self, emotion: str, user_message: str = "", 
                         confidence: float = 0.0, context: Dict = None) -> str:
        """
        Generate a complete empathetic response using the 5-step strategy
        
        Args:
            emotion: Detected emotion (sad, happy, angry, fearful, etc.)
            user_message: Original user message for context
            confidence: Confidence score of emotion detection
            context: Additional context (conversation history, etc.)
        
        Returns:
            Complete empathetic response string
        """
        # Normalize emotion
        emotion = emotion.lower()
        
        # Map similar emotions
        emotion_mapping = {
            'sadness': 'sad',
            'happiness': 'happy',
            'joy': 'happy',
            'anger': 'angry',
            'fear': 'fearful',
            'anxiety': 'anxious',
            'worried': 'anxious',
            'nervous': 'anxious',
            'surprise': 'surprised',
        }
        
        emotion = emotion_mapping.get(emotion, emotion)
        
        # Use neutral if emotion not found
        if emotion not in self.acknowledgments:
            emotion = 'neutral'
        
        # Build the 5-step response
        response_parts = []
        
        # Step 1: Acknowledge & Empathize
        acknowledgment = random.choice(self.acknowledgments[emotion])
        response_parts.append(acknowledgment)
        
        # Step 2: Invite Expression
        invitation = random.choice(self.invitations[emotion])
        response_parts.append(invitation)
        
        # Step 3: Offer Gentle Support (context-dependent)
        if confidence > 0.6 or (context and context.get('conversation_turn', 0) > 1):
            support = random.choice(self.support[emotion])
            response_parts.append(support)
        
        # Step 4: Suggest Calming Action
        calming_action = random.choice(self.calming_actions[emotion])
        response_parts.append(f"If you'd like, {calming_action.lower()}")
        
        # Step 5: Reassurance
        reassurance = random.choice(self.reassurances[emotion])
        response_parts.append(reassurance)
        
        # Join with proper spacing
        response = " ".join(response_parts)
        
        return response
    
    def get_quick_acknowledgment(self, emotion: str) -> str:
        """Get a quick acknowledgment without full 5-step response"""
        emotion = emotion.lower()
        emotion_mapping = {
            'sadness': 'sad',
            'happiness': 'happy',
            'joy': 'happy',
            'anger': 'angry',
            'fear': 'fearful',
            'anxiety': 'anxious',
        }
        emotion = emotion_mapping.get(emotion, emotion)
        
        if emotion not in self.acknowledgments:
            emotion = 'neutral'
        
        return random.choice(self.acknowledgments[emotion])
    
    def get_calming_suggestion(self, emotion: str) -> str:
        """Get just a calming action suggestion"""
        emotion = emotion.lower()
        if emotion not in self.calming_actions:
            emotion = 'neutral'
        
        return random.choice(self.calming_actions[emotion])
    
    def enhance_ai_response(self, ai_response: str, emotion: str, 
                           confidence: float = 0.0) -> str:
        """
        Enhance an existing AI response with empathetic elements
        
        Args:
            ai_response: Response from AI model (Cohere, etc.)
            emotion: Detected emotion
            confidence: Confidence score
        
        Returns:
            Enhanced response with empathetic framing
        """
        if confidence < 0.5:
            # Low confidence, just return AI response
            return ai_response
        
        # Add emotion-aware introduction
        emotion = emotion.lower()
        if emotion not in self.acknowledgments:
            emotion = 'neutral'
        
        acknowledgment = random.choice(self.acknowledgments[emotion])
        
        # Combine acknowledgment with AI response
        if confidence > 0.7:
            enhanced_response = f"{acknowledgment}\n\n{ai_response}"
        else:
            enhanced_response = ai_response
        
        return enhanced_response


# Global instance
_response_generator = None


def get_response_generator() -> EmpatheticResponseGenerator:
    """Get or create the global response generator instance"""
    global _response_generator
    if _response_generator is None:
        _response_generator = EmpatheticResponseGenerator()
    return _response_generator


def generate_empathetic_response(emotion: str, user_message: str = "",
                                 confidence: float = 0.0, context: Dict = None) -> str:
    """
    Convenience function to generate empathetic response
    
    Args:
        emotion: Detected emotion
        user_message: User's message
        confidence: Confidence score
        context: Additional context
    
    Returns:
        Empathetic response string
    """
    generator = get_response_generator()
    return generator.generate_response(emotion, user_message, confidence, context)


if __name__ == "__main__":
    # Test the empathetic response generator
    print("\n" + "="*70)
    print("Testing Empathetic Response Generator")
    print("="*70)
    
    generator = EmpatheticResponseGenerator()
    
    test_emotions = ['sad', 'happy', 'angry', 'fearful', 'anxious']
    
    for emotion in test_emotions:
        print(f"\n{'='*70}")
        print(f"Emotion: {emotion.upper()}")
        print('='*70)
        response = generator.generate_response(emotion, confidence=0.8)
        print(response)
    
    print("\n" + "="*70)
    print("✅ Empathetic Response Generator Ready!")
    print("="*70)
