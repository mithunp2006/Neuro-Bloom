"""
Psychological Assessment Module
Evidence-based questionnaire system for mood and mental health screening
"""

from typing import Dict, List, Tuple
from datetime import datetime
import json

class PsychologicalAssessment:
    """
    Evidence-based psychological assessment using validated screening questions
    Combines elements from PHQ-9, GAD-7, and PSS scales
    """
    
    # Assessment questions with scoring weights
    ASSESSMENT_QUESTIONS = [
        {
            "id": 1,
            "question": "Over the past week, how often have you felt down, depressed, or hopeless?",
            "type": "depression",
            "options": [
                {"text": "Not at all", "score": 0},
                {"text": "Several days", "score": 1},
                {"text": "More than half the days", "score": 2},
                {"text": "Nearly every day", "score": 3}
            ]
        },
        {
            "id": 2,
            "question": "How often have you felt nervous, anxious, or on edge?",
            "type": "anxiety",
            "options": [
                {"text": "Not at all", "score": 0},
                {"text": "Several days", "score": 1},
                {"text": "More than half the days", "score": 2},
                {"text": "Nearly every day", "score": 3}
            ]
        },
        {
            "id": 3,
            "question": "In the past week, how often have you felt that you could not stop or control worrying?",
            "type": "anxiety",
            "options": [
                {"text": "Not at all", "score": 0},
                {"text": "Several days", "score": 1},
                {"text": "More than half the days", "score": 2},
                {"text": "Nearly every day", "score": 3}
            ]
        },
        {
            "id": 4,
            "question": "How often have you had little interest or pleasure in doing things?",
            "type": "depression",
            "options": [
                {"text": "Not at all", "score": 0},
                {"text": "Several days", "score": 1},
                {"text": "More than half the days", "score": 2},
                {"text": "Nearly every day", "score": 3}
            ]
        },
        {
            "id": 5,
            "question": "In the past month, how often have you felt that you were unable to control the important things in your life?",
            "type": "stress",
            "options": [
                {"text": "Never", "score": 0},
                {"text": "Almost never", "score": 1},
                {"text": "Sometimes", "score": 2},
                {"text": "Fairly often", "score": 3},
                {"text": "Very often", "score": 4}
            ]
        }
    ]
    
    @staticmethod
    def get_questions() -> List[Dict]:
        """Return all assessment questions"""
        return PsychologicalAssessment.ASSESSMENT_QUESTIONS
    
    @staticmethod
    def calculate_scores(responses: Dict[int, int]) -> Dict:
        """
        Calculate psychological scores from user responses
        
        Args:
            responses: Dictionary mapping question_id to selected option score
            
        Returns:
            Dictionary with depression, anxiety, stress scores and interpretations
        """
        depression_score = 0
        anxiety_score = 0
        stress_score = 0
        
        for question in PsychologicalAssessment.ASSESSMENT_QUESTIONS:
            q_id = question['id']
            if q_id in responses:
                score = responses[q_id]
                q_type = question['type']
                
                if q_type == 'depression':
                    depression_score += score
                elif q_type == 'anxiety':
                    anxiety_score += score
                elif q_type == 'stress':
                    stress_score += score
        
        # Calculate percentages (normalized to 100)
        max_depression = 6  # 2 questions × max 3 points
        max_anxiety = 6     # 2 questions × max 3 points
        max_stress = 4      # 1 question × max 4 points
        
        depression_percentage = (depression_score / max_depression) * 100 if max_depression > 0 else 0
        anxiety_percentage = (anxiety_score / max_anxiety) * 100 if max_anxiety > 0 else 0
        stress_percentage = (stress_score / max_stress) * 100 if max_stress > 0 else 0
        
        # Overall mental health score (inverse of weighted average)
        weighted_avg = (depression_percentage * 0.35 + anxiety_percentage * 0.35 + stress_percentage * 0.30)
        overall_wellbeing = 100 - weighted_avg
        
        return {
            'depression': {
                'score': depression_score,
                'max': max_depression,
                'percentage': round(depression_percentage, 1),
                'level': PsychologicalAssessment._get_level(depression_percentage),
                'interpretation': PsychologicalAssessment._get_depression_interpretation(depression_percentage)
            },
            'anxiety': {
                'score': anxiety_score,
                'max': max_anxiety,
                'percentage': round(anxiety_percentage, 1),
                'level': PsychologicalAssessment._get_level(anxiety_percentage),
                'interpretation': PsychologicalAssessment._get_anxiety_interpretation(anxiety_percentage)
            },
            'stress': {
                'score': stress_score,
                'max': max_stress,
                'percentage': round(stress_percentage, 1),
                'level': PsychologicalAssessment._get_level(stress_percentage),
                'interpretation': PsychologicalAssessment._get_stress_interpretation(stress_percentage)
            },
            'overall_wellbeing': {
                'percentage': round(overall_wellbeing, 1),
                'level': PsychologicalAssessment._get_wellbeing_level(overall_wellbeing),
                'primary_concern': PsychologicalAssessment._get_primary_concern(
                    depression_percentage, anxiety_percentage, stress_percentage
                )
            },
            'timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def _get_level(percentage: float) -> str:
        """Get severity level from percentage"""
        if percentage < 25:
            return 'minimal'
        elif percentage < 50:
            return 'mild'
        elif percentage < 75:
            return 'moderate'
        else:
            return 'severe'
    
    @staticmethod
    def _get_wellbeing_level(percentage: float) -> str:
        """Get wellbeing level from percentage"""
        if percentage >= 75:
            return 'excellent'
        elif percentage >= 60:
            return 'good'
        elif percentage >= 40:
            return 'fair'
        else:
            return 'needs attention'
    
    @staticmethod
    def _get_primary_concern(dep: float, anx: float, stress: float) -> str:
        """Identify primary concern area"""
        max_val = max(dep, anx, stress)
        if max_val < 25:
            return 'none - wellbeing is good'
        elif dep == max_val:
            return 'depression symptoms'
        elif anx == max_val:
            return 'anxiety symptoms'
        else:
            return 'stress levels'
    
    @staticmethod
    def _get_depression_interpretation(percentage: float) -> str:
        """Get depression interpretation"""
        if percentage < 25:
            return "You're showing minimal signs of depression. Your mood appears to be generally positive."
        elif percentage < 50:
            return "You're experiencing mild depressive symptoms. Some support and self-care strategies may be helpful."
        elif percentage < 75:
            return "You're experiencing moderate depressive symptoms. Consider speaking with a mental health professional."
        else:
            return "You're experiencing significant depressive symptoms. We strongly recommend consulting a mental health professional."
    
    @staticmethod
    def _get_anxiety_interpretation(percentage: float) -> str:
        """Get anxiety interpretation"""
        if percentage < 25:
            return "You're showing minimal signs of anxiety. Your stress levels appear manageable."
        elif percentage < 50:
            return "You're experiencing mild anxiety. Relaxation techniques and mindfulness may be beneficial."
        elif percentage < 75:
            return "You're experiencing moderate anxiety. Professional guidance could help you develop coping strategies."
        else:
            return "You're experiencing significant anxiety. We recommend seeking support from a mental health professional."
    
    @staticmethod
    def _get_stress_interpretation(percentage: float) -> str:
        """Get stress interpretation"""
        if percentage < 25:
            return "Your stress levels are low. You seem to be managing daily pressures well."
        elif percentage < 50:
            return "You're experiencing mild stress. Regular self-care practices can help maintain balance."
        elif percentage < 75:
            return "You're experiencing moderate stress. Consider stress management techniques and support."
        else:
            return "You're experiencing high stress levels. Professional support may help you develop effective coping strategies."
    
    @staticmethod
    def get_recommendations(scores: Dict) -> List[Dict]:
        """
        Get personalized recommendations based on assessment scores
        
        Args:
            scores: Dictionary from calculate_scores()
            
        Returns:
            List of recommendation dictionaries
        """
        recommendations = []
        
        # Depression recommendations
        if scores['depression']['percentage'] >= 50:
            recommendations.append({
                'type': 'professional',
                'priority': 'high',
                'title': 'Consider Professional Support',
                'description': 'Your responses suggest you may benefit from speaking with a mental health professional.',
                'action': 'Find resources in our support section'
            })
            recommendations.append({
                'type': 'activity',
                'priority': 'high',
                'title': 'Mood-Lifting VR Therapy',
                'description': 'Try our immersive VR experiences designed to improve mood and emotional wellbeing.',
                'action': 'Launch VR Therapy',
                'link': '/vr-games'
            })
        
        # Anxiety recommendations
        if scores['anxiety']['percentage'] >= 50:
            recommendations.append({
                'type': 'breathing',
                'priority': 'high',
                'title': 'Breathing Exercises',
                'description': 'Guided breathing exercises can help reduce anxiety and promote calm.',
                'action': 'Start breathing exercise',
                'link': '/vr-games#breathing'
            })
            recommendations.append({
                'type': 'mindfulness',
                'priority': 'medium',
                'title': 'Mindfulness Practice',
                'description': 'Regular mindfulness can help manage anxious thoughts and feelings.',
                'action': 'Begin mindfulness session'
            })
        
        # Stress recommendations
        if scores['stress']['percentage'] >= 50:
            recommendations.append({
                'type': 'relaxation',
                'priority': 'high',
                'title': 'Relaxation Therapy',
                'description': 'Our VR relaxation environments can help reduce stress and tension.',
                'action': 'Enter relaxation space',
                'link': '/vr-games#relaxation'
            })
            recommendations.append({
                'type': 'chatbot',
                'priority': 'medium',
                'title': 'Talk to Our AI Therapist',
                'description': 'Share your concerns with our empathetic AI companion.',
                'action': 'Start conversation',
                'link': '/chatbot'
            })
        
        # General wellbeing recommendations
        if scores['overall_wellbeing']['percentage'] < 60:
            recommendations.append({
                'type': 'general',
                'priority': 'medium',
                'title': 'Regular Check-ins',
                'description': 'Track your emotional wellbeing over time to identify patterns.',
                'action': 'View dashboard',
                'link': '/dashboard'
            })
        
        return recommendations


class EmotionTracker:
    """
    Track user emotions throughout their session
    Calculate emotion deltas and generate insights
    """
    
    def __init__(self):
        self.sessions = {}
    
    def start_session(self, session_id: str, initial_emotion: Dict, assessment_scores: Dict = None):
        """
        Start tracking a new session
        
        Args:
            session_id: Unique session identifier
            initial_emotion: Initial emotion data (from facial detection)
            assessment_scores: Optional psychological assessment scores
        """
        self.sessions[session_id] = {
            'session_id': session_id,
            'start_time': datetime.now().isoformat(),
            'initial_emotion': initial_emotion,
            'assessment_scores': assessment_scores,
            'emotion_checkpoints': [],
            'interactions': [],
            'end_emotion': None,
            'end_time': None
        }
    
    def add_checkpoint(self, session_id: str, emotion: Dict, context: str = ''):
        """Add an emotion checkpoint during the session"""
        if session_id in self.sessions:
            self.sessions[session_id]['emotion_checkpoints'].append({
                'timestamp': datetime.now().isoformat(),
                'emotion': emotion,
                'context': context
            })
    
    def add_interaction(self, session_id: str, interaction_type: str, data: Dict):
        """Log user interactions (chatbot, VR, etc.)"""
        if session_id in self.sessions:
            self.sessions[session_id]['interactions'].append({
                'timestamp': datetime.now().isoformat(),
                'type': interaction_type,
                'data': data
            })
    
    def end_session(self, session_id: str, final_emotion: Dict) -> Dict:
        """
        End session and calculate emotion delta
        
        Args:
            session_id: Session identifier
            final_emotion: Final emotion data
            
        Returns:
            Dictionary with session summary and analytics
        """
        if session_id not in self.sessions:
            return {'error': 'Session not found'}
        
        session = self.sessions[session_id]
        session['end_emotion'] = final_emotion
        session['end_time'] = datetime.now().isoformat()
        
        # Calculate emotion delta
        delta = self._calculate_emotion_delta(
            session['initial_emotion'],
            final_emotion,
            session['emotion_checkpoints']
        )
        
        session['emotion_delta'] = delta
        
        return {
            'session_id': session_id,
            'duration': self._calculate_duration(session['start_time'], session['end_time']),
            'emotion_delta': delta,
            'summary': self._generate_summary(session),
            'session_data': session
        }
    
    def _calculate_emotion_delta(self, initial: Dict, final: Dict, checkpoints: List) -> Dict:
        """Calculate emotion change metrics"""
        # Map emotions to valence scores (-1 to 1)
        valence_map = {
            'happy': 1.0,
            'neutral': 0.0,
            'surprise': 0.3,
            'sad': -0.8,
            'angry': -0.9,
            'fear': -0.7,
            'disgust': -0.6
        }
        
        initial_valence = valence_map.get(initial.get('emotion', 'neutral'), 0.0)
        final_valence = valence_map.get(final.get('emotion', 'neutral'), 0.0)
        
        valence_change = final_valence - initial_valence
        
        # Calculate average emotion throughout session
        all_emotions = [initial] + [cp['emotion'] for cp in checkpoints] + [final]
        avg_valence = sum(valence_map.get(e.get('emotion', 'neutral'), 0.0) for e in all_emotions) / len(all_emotions)
        
        return {
            'initial_emotion': initial.get('emotion', 'unknown'),
            'final_emotion': final.get('emotion', 'unknown'),
            'valence_change': round(valence_change, 2),
            'change_percentage': round(valence_change * 50, 1),  # Scale to -50 to +50
            'average_valence': round(avg_valence, 2),
            'improvement': valence_change > 0.1,
            'interpretation': self._interpret_delta(valence_change)
        }
    
    def _interpret_delta(self, valence_change: float) -> str:
        """Interpret emotion change"""
        if valence_change > 0.3:
            return "Significant positive improvement - Your mood improved notably during this session!"
        elif valence_change > 0.1:
            return "Positive improvement - You're feeling better than when you started."
        elif valence_change > -0.1:
            return "Stable mood - Your emotional state remained consistent."
        elif valence_change > -0.3:
            return "Slight decline - You may need additional support or rest."
        else:
            return "Concerning decline - Please consider reaching out for professional support."
    
    def _calculate_duration(self, start: str, end: str) -> str:
        """Calculate session duration"""
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)
        duration = end_dt - start_dt
        
        minutes = int(duration.total_seconds() / 60)
        return f"{minutes} minutes"
    
    def _generate_summary(self, session: Dict) -> str:
        """Generate human-readable session summary"""
        delta = session.get('emotion_delta', {})
        interactions = len(session.get('interactions', []))
        checkpoints = len(session.get('emotion_checkpoints', []))
        
        summary = f"Session lasted {self._calculate_duration(session['start_time'], session['end_time'])}. "
        summary += f"You had {interactions} interactions and {checkpoints} emotion checkpoints. "
        summary += delta.get('interpretation', 'No significant mood changes detected.')
        
        return summary
    
    def get_session_data(self, session_id: str) -> Dict:
        """Retrieve session data"""
        return self.sessions.get(session_id, {})


# Global tracker instance
_tracker_instance = None

def get_emotion_tracker() -> EmotionTracker:
    """Get global emotion tracker instance"""
    global _tracker_instance
    if _tracker_instance is None:
        _tracker_instance = EmotionTracker()
    return _tracker_instance
