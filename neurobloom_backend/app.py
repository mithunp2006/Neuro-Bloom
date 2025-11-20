"""
NeuroBloom - Advanced AI Mental Wellness Platform
Features:
- FER2013 Facial Emotion Recognition (No Luxand API)
- Psychological Assessment System
- Session-based Emotion Tracking (Entry/Exit)
- Context-Aware AI Chatbot (Non-template)
- VR Therapy Games with WASD Controls
- Professional Mental Health Design
"""

from flask import Flask, render_template, request, jsonify, session, send_from_directory, redirect, url_for
from flask_cors import CORS
import requests
import os
import json
from datetime import datetime
import secrets
import tempfile
from werkzeug.utils import secure_filename
import base64
from io import BytesIO
from PIL import Image
import numpy as np
import cv2

# Import modules
import db
from dotenv import load_dotenv
import psychological_assessment
import emotion_recognition
import empathetic_responses
import utils

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
CORS(app)

# Initialize database
try:
    print("\n🔄 Initializing database...")
    db.initialize_database()
    print("✓ Database initialized")
except Exception as e:
    print(f"⚠️  Database warning: {e}")

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    # API Keys
    COHERE_API_KEY = os.getenv('COHERE_API_KEY', '')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    
    # Upload Configuration
    UPLOAD_FOLDER = tempfile.gettempdir()
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    ALLOWED_AUDIO = {'wav', 'mp3', 'ogg', 'webm', 'm4a'}

# Initialize Pretrained Emotion Detector
try:
    emotion_detector = utils.get_emotion_detector()
    print("✓ Pretrained emotion detection model loaded")
except Exception as e:
    print(f"⚠ Failed to load emotion detector: {e}")
    emotion_detector = None

# Initialize Emotion Tracker
emotion_tracker = psychological_assessment.get_emotion_tracker()
print("✓ Emotion tracker initialized")

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def allowed_file(filename, allowed_set):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set

def get_or_create_session_id():
    """Get or create session ID for tracking"""
    if 'session_id' not in session:
        session['session_id'] = secrets.token_urlsafe(32)
    return session['session_id']

def get_or_create_user_id():
    """Get or create user ID"""
    if 'user_id' not in session:
        try:
            session_id = get_or_create_session_id()
            user_id = db.create_user(
                username=f"user_{session_id[:16]}",
                email=f"user_{session_id[:16]}@neurobloom.com"
            )
            session['user_id'] = user_id
        except Exception as e:
            print(f"Error creating user: {e}")
            session['user_id'] = None
    return session['user_id']

# ============================================================================
# ROUTES - Main Pages
# ============================================================================

@app.route('/')
def index():
    """Main landing page - Professional Replika-style design"""
    session_id = get_or_create_session_id()
    # Use new professional homepage matching Replika.com
    return render_template('index.html')

@app.route('/favicon.ico')
def favicon():
    """Return favicon to prevent 404 errors"""
    return '', 204  # No content response

@app.route('/homepage-old')
def homepage_old():
    """Old Replika-inspired homepage (purple/pink colors)"""
    return render_template('index_replika.html')

@app.route('/camera')
def camera():
    """Emotion detection via camera"""
    return render_template('camera.html')

@app.route('/chatbot')
def chatbot():
    """AI Therapist chatbot - Context-aware, emotion-based"""
    return render_template('chatbot.html')

@app.route('/solar-system')
def solar_system():
    """Interactive Solar System Exploration"""
    return render_template('solar_system.html')

@app.route('/space-therapy')
def space_therapy():
    """Redirect to solar system"""
    return redirect(url_for('solar_system'))

@app.route('/api/log-session-event', methods=['POST'])
def log_session_event():
    """Log user session events (room entry/exit, interactions, emotions)"""
    try:
        data = request.get_json()
        event_type = data.get('eventType')
        timestamp = data.get('timestamp')
        event_data = data.get('data', {})
        location = data.get('location', '')
        
        user_id = get_or_create_user_id()
        
        # Log to database if available
        if user_id:
            try:
                db.log_user_event(user_id, event_type, event_data, location)
            except Exception as db_error:
                print(f"Database logging failed: {db_error}")
        
        # Log to console for debugging
        print(f"📊 Session Event: {event_type} | Location: {location} | User: {user_id}")
        if event_data:
            print(f"   Data: {event_data}")
        
        return jsonify({
            'status': 'success',
            'message': 'Event logged successfully'
        })
        
    except Exception as e:
        print(f"Error logging session event: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

# API Routes for emotion tracking
@app.route('/api/detect-emotion', methods=['POST'])
def detect_emotion_realtime():
    """Real-time emotion detection for virtual room"""
    return detect_emotion()  # Reuse existing function

@app.route('/api/log-session-start', methods=['POST'])
def log_session_start():
    """Log session start with initial emotion"""
    try:
        data = request.get_json()
        session_id = get_or_create_session_id()
        
        # Initialize session tracking
        if 'emotion_checkpoints' not in session:
            session['emotion_checkpoints'] = []
        
        session['session_start_time'] = data.get('timestamp', datetime.now().isoformat())
        session['session_start_location'] = data.get('location', 'unknown')
        
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/log-session-end', methods=['POST'])
def log_session_end():
    """Log session end with final emotion and duration"""
    try:
        data = request.get_json()
        session_id = get_or_create_session_id()
        
        session['session_end_time'] = data.get('timestamp', datetime.now().isoformat())
        session['session_duration'] = data.get('duration', 0)
        
        # Save to database
        user_id = get_or_create_user_id()
        if user_id:
            try:
                start_emotion = session.get('emotion_checkpoints', [{}])[0].get('emotion', 'neutral')
                end_emotion = session.get('emotion_checkpoints', [{}])[-1].get('emotion', 'neutral')
                
                db.save_session_summary(user_id, {
                    'start_emotion': start_emotion,
                    'end_emotion': end_emotion,
                    'duration': data.get('duration', 0),
                    'checkpoints': session.get('emotion_checkpoints', [])
                })
            except:
                pass
        
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# API Routes for emotion tracking
@app.route('/api/emotion/track-entry', methods=['POST'])
def track_entry_emotion():
    """Track user's emotion when entering the platform"""
    try:
        data = request.get_json()
        emotion = data.get('emotion')
        
        session['entry_emotion'] = emotion
        session['entry_time'] = datetime.now().isoformat()
        
        return jsonify({
            'status': 'success',
            'message': 'Entry emotion tracked'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/emotion/track-exit', methods=['POST'])
def track_exit_emotion():
    """Track user's emotion when leaving and calculate improvement"""
    try:
        data = request.get_json()
        exit_emotion = data.get('emotion')
        entry_emotion = session.get('entry_emotion')
        
        if not entry_emotion:
            return jsonify({
                'status': 'success',
                'message': 'No entry emotion recorded'
            })
        
        # Emotion valence scores
        valence_map = {
            'happy': 1.0,
            'surprise': 0.5,
            'neutral': 0.0,
            'sad': -0.7,
            'angry': -0.8,
            'fear': -0.9,
            'disgust': -0.6
        }
        
        entry_valence = valence_map.get(entry_emotion, 0)
        exit_valence = valence_map.get(exit_emotion, 0)
        improvement = exit_valence - entry_valence
        
        result = {
            'status': 'success',
            'entry_emotion': entry_emotion,
            'exit_emotion': exit_emotion,
            'improvement': improvement,
            'message': 'Emotion tracked successfully'
        }
        
        # Store in database if user_id exists
        user_id = get_or_create_user_id()
        if user_id:
            try:
                db.log_emotion_session(user_id, entry_emotion, exit_emotion, improvement)
            except:
                pass
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/dashboard')
def dashboard():
    """User dashboard with emotion tracking"""
    return render_template('dashboard.html')

@app.route('/games')
def games():
    """Games section for mental wellness therapy"""
    return render_template('games.html')

@app.route('/test-emotion')
def test_emotion():
    """Test page for pretrained emotion model"""
    return render_template('test_emotion.html')

@app.route('/chatbot-floating')
def chatbot_floating():
    """Floating chatbot with psychological assessment"""
    return render_template('chatbot_floating.html')

@app.route('/emotion-summary')
def emotion_summary():
    """Emotion journey summary page"""
    return render_template('emotion_summary.html')

# ============================================================================
# API ROUTES - Assessment
# ============================================================================

# Duplicate route removed - using the newer implementation at line 931

# ============================================================================
# API ROUTES - Emotion Detection
# ============================================================================

@app.route('/api/emotion/detect', methods=['POST'])
def detect_emotion():
    """
    Detect emotion from image using pretrained model
    Supports both file upload and base64 image data
    """
    # Check if emotion detector is available
    if emotion_detector is None:
        return jsonify({
            'status': 'error',
            'message': 'Emotion detection not available. Please ensure emotion_model.h5 is in models/ folder.',
            'emotions': []
        }), 200
    
    try:
        image = None
        
        # Check for file upload
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
                image = Image.open(file.stream).convert('RGB')
        
        # Check for base64 data (multiple parameter names for compatibility)
        elif 'image_data' in request.json or 'image' in request.json:
            image_data = request.json.get('image_data') or request.json.get('image')
            # Remove data URL prefix if present
            if 'base64,' in image_data:
                image_data = image_data.split('base64,')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes)).convert('RGB')
        
        if image is None:
            return jsonify({'error': 'No image provided'}), 400
        
        # Convert PIL Image to numpy array for face detection
        image_np = np.array(image)
        
        # Convert RGB to BGR (OpenCV format)
        if len(image_np.shape) == 3 and image_np.shape[2] == 3:
            image_cv = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
        else:
            image_cv = image_np
        
        # Detect faces and emotions
        result = emotion_detector.process_image(image_cv)
        
        if not result.get('success'):
            return jsonify({
                'status': 'no_face',
                'message': result.get('error', 'No face detected in image')
            }), 200
        
        # Get emotion data
        emotion = result['emotion']
        confidence = result['confidence']
        all_emotions = result['probabilities']
        face_location = result.get('face_location', {})
        
        # Track emotion checkpoint
        session_id = get_or_create_session_id()
        emotion_data = {
            'emotion': emotion,
            'confidence': confidence,
            'all_emotions': all_emotions,
            'face_location': face_location
        }
        emotion_tracker.add_checkpoint(
            session_id,
            emotion_data,
            context='camera_detection'
        )
        
        # Save to database
        user_id = get_or_create_user_id()
        if user_id:
            try:
                db.save_emotion_session(
                    user_id,
                    emotion,
                    confidence,
                    all_emotions,
                    source_type='camera'
                )
            except Exception as e:
                print(f"Error saving emotion: {e}")
        
        # Store in session
        if 'emotion_history' not in session:
            session['emotion_history'] = []
        
        session['emotion_history'].append({
            'emotion': emotion,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat(),
            'source': 'camera'
        })
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'confidence': float(confidence),
            'all_emotions': all_emotions,
            'face_location': face_location,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        print(f"Error in emotion detection: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/emotion/voice', methods=['POST'])
def detect_voice_emotion():
    """Detect emotion from voice/audio"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if not allowed_file(audio_file.filename, Config.ALLOWED_AUDIO):
            return jsonify({'error': 'Invalid audio format'}), 400
        
        # Save temporarily
        filename = secure_filename(audio_file.filename) or f"audio_{secrets.token_hex(8)}.wav"
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        audio_file.save(filepath)
        
        try:
            # Analyze emotion
            result = emotion_recognition.analyze_voice_emotion(filepath)
            
            emotion = result['emotion']
            confidence = result['confidence']
            
            # Track and save
            session_id = get_or_create_session_id()
            emotion_tracker.add_checkpoint(
                session_id,
                {'emotion': emotion, 'confidence': confidence},
                context='voice_detection'
            )
            
            user_id = get_or_create_user_id()
            if user_id:
                try:
                    db.save_emotion_session(
                        user_id, emotion, confidence,
                        result.get('all_emotions', {}),
                        source_type='voice'
                    )
                except Exception as e:
                    print(f"Error saving voice emotion: {e}")
            
            return jsonify({
                'status': 'success',
                'emotion': emotion,
                'confidence': confidence,
                'all_emotions': result.get('all_emotions', {}),
                'timestamp': datetime.now().isoformat()
            })
        
        finally:
            # Cleanup
            if os.path.exists(filepath):
                os.remove(filepath)
    
    except Exception as e:
        print(f"Error in voice emotion detection: {e}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# API ROUTES - Session Tracking
# ============================================================================

@app.route('/api/session/start', methods=['POST'])
def start_session():
    """Start emotion tracking session"""
    try:
        data = request.get_json() or {}
        
        session_id = get_or_create_session_id()
        
        # Get initial emotion
        initial_emotion = data.get('initial_emotion', {
            'emotion': 'neutral',
            'confidence': 0.0
        })
        
        # Get assessment scores if available
        assessment_scores = session.get('assessment_results')
        
        # Start tracking
        emotion_tracker.start_session(
            session_id,
            initial_emotion,
            assessment_scores
        )
        
        session['session_started'] = True
        session['session_start_time'] = datetime.now().isoformat()
        
        return jsonify({
            'status': 'success',
            'session_id': session_id,
            'message': 'Session tracking started'
        })
    
    except Exception as e:
        print(f"Error starting session: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/end', methods=['POST'])
def end_session():
    """End session and calculate emotion delta"""
    try:
        data = request.get_json() or {}
        
        session_id = get_or_create_session_id()
        
        # Get final emotion
        final_emotion = data.get('final_emotion', {
            'emotion': 'neutral',
            'confidence': 0.0
        })
        
        # End tracking
        result = emotion_tracker.end_session(session_id, final_emotion)
        
        # Save session summary to database
        user_id = get_or_create_user_id()
        if user_id:
            try:
                db.save_session_summary(user_id, result)
            except Exception as e:
                print(f"Error saving session summary: {e}")
        
        session['session_ended'] = True
        session['session_result'] = result
        
        return jsonify({
            'status': 'success',
            'result': result
        })
    
    except Exception as e:
        print(f"Error ending session: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/checkpoint', methods=['POST'])
def add_checkpoint():
    """Add emotion checkpoint during session"""
    try:
        data = request.get_json()
        
        session_id = get_or_create_session_id()
        emotion = data.get('emotion', {})
        context = data.get('context', '')
        
        emotion_tracker.add_checkpoint(session_id, emotion, context)
        
        return jsonify({'status': 'success'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# API ROUTES - Chatbot
# ============================================================================

# Store conversation history
conversation_sessions = {}

def get_conversation_history(session_id):
    """Get conversation history"""
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = []
    return conversation_sessions[session_id]

def add_to_conversation(session_id, role, content):
    """Add message to conversation"""
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = []
    
    conversation_sessions[session_id].append({
        'role': role,
        'content': content,
        'timestamp': datetime.now().isoformat()
    })
    
    # Keep last 20 messages
    if len(conversation_sessions[session_id]) > 20:
        conversation_sessions[session_id] = conversation_sessions[session_id][-20:]

@app.route('/api/chat/message', methods=['POST'])
def chat_message():
    """
    Handle chat message with emotion-aware, contextual AI
    Non-template responses based on live emotion and assessment
    """
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'Empty message'}), 400
        
        session_id = get_or_create_session_id()
        
        # Get conversation history
        history = get_conversation_history(session_id)
        
        # Get current emotional context
        current_emotion = session.get('emotion_history', [])[-1] if session.get('emotion_history') else None
        assessment_results = session.get('assessment_results')
        
        # Add user message to history
        add_to_conversation(session_id, 'user', message)
        
        # Get AI response with emotional context
        response = get_contextual_ai_response(
            message,
            history,
            current_emotion,
            assessment_results
        )
        
        if response:
            # Add AI response to history
            add_to_conversation(session_id, 'assistant', response)
            
            # Track interaction
            emotion_tracker.add_interaction(
                session_id,
                'chat',
                {'message': message, 'response': response}
            )
            
            return jsonify({
                'status': 'success',
                'response': response,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({'error': 'Failed to generate response'}), 500
    
    except Exception as e:
        print(f"Error in chat: {e}")
        return jsonify({'error': str(e)}), 500

def get_contextual_ai_response(message, history, current_emotion, assessment_results):
    """
    Generate contextual, non-template AI response
    Based on: conversation context, detected emotion, assessment scores, initial assessment
    """
    try:
        if not Config.COHERE_API_KEY:
            return "I apologize, but the AI service is not configured. Please contact support."
        
        import cohere
        co = cohere.Client(Config.COHERE_API_KEY)
        
        # Build emotional context
        emotion_context = ""
        if current_emotion:
            emotion_context = f"User's current detected emotion: {current_emotion.get('emotion', 'unknown')} (confidence: {current_emotion.get('confidence', 0):.0%})"
        
        # Check for initial psychological assessment from homepage modal
        initial_assessment = session.get('initial_psych_assessment')
        if initial_assessment and len(history) == 0:
            # First message - use the comprehensive initial assessment
            
            # Check if it's the new comprehensive format
            if 'emotional_score' in initial_assessment:
                # New comprehensive format
                mood = initial_assessment.get('mood', '')
                emotional_state = initial_assessment.get('emotional_state', 'unknown')
                emotional_score = initial_assessment.get('emotional_score', 5)
                energy = initial_assessment.get('energy_level', 5)
                stress = initial_assessment.get('stress_level', 5)
                sleep = initial_assessment.get('sleep_quality', 'unknown')
                primary_concern = initial_assessment.get('primary_concern', 'general wellness')
                
                emotion_context += f"\n\n=== INITIAL PSYCHOLOGICAL ASSESSMENT ===\n"
                emotion_context += f"User's Mood Description: \"{mood}\"\n"
                emotion_context += f"Overall Emotional State: {emotional_state} (Score: {emotional_score:.1f}/10)\n"
                emotion_context += f"Energy Level: {energy}/10\n"
                emotion_context += f"Stress Level: {stress}/10\n"
                emotion_context += f"Sleep Quality: {sleep}\n"
                emotion_context += f"Primary Concern: {primary_concern}\n"
                
                if 'detected_emotion' in initial_assessment:
                    emotion_context += f"Detected Emotion from Mood: {initial_assessment['detected_emotion']} ({initial_assessment.get('emotion_confidence', 0):.0%})\n"
                
                emotion_context += "=========================================\n\n"
                emotion_context += "IMPORTANT: Use this assessment data to:\n"
                emotion_context += "- Provide highly personalized initial greeting\n"
                emotion_context += "- Address their specific concerns immediately\n"
                emotion_context += "- Adapt your empathy level to their emotional state\n"
                emotion_context += "- Ask relevant follow-up questions based on their energy, stress, and sleep data\n"
            else:
                # Old single-response format
                initial_response = initial_assessment.get('response', '')
                initial_emotion = session.get('initial_emotion_state', {})
                
                emotion_context += f"\n\nInitial User Statement: \"{initial_response}\""
                if initial_emotion:
                    emotion_context += f"\nInitial Emotion Analysis: {initial_emotion.get('emotion')} (confidence: {initial_emotion.get('confidence', 0):.0%})"
        
        # Build assessment context
        assessment_context = ""
        if assessment_results:
            wellbeing = assessment_results.get('overall_wellbeing', {})
            primary_concern = wellbeing.get('primary_concern', 'none')
            assessment_context = f"Assessment shows primary concern: {primary_concern}"
        
        # Analyze message intent
        intent = analyze_message_intent(message, history)
        
        # Build context-aware system prompt
        system_prompt = build_contextual_prompt(
            intent,
            emotion_context,
            assessment_context,
            len(history)
        )
        
        # Build chat history for Cohere
        chat_history = []
        for msg in history[-10:]:  # Last 10 messages
            role = "USER" if msg['role'] == 'user' else "CHATBOT"
            chat_history.append({
                "role": role,
                "message": msg['content']
            })
        
        # Generate response
        response = co.chat(
            message=message,
            chat_history=chat_history,
            preamble=system_prompt,
            model='command-r-08-2024',
            temperature=0.8,
            max_tokens=400
        )
        
        return response.text
    
    except Exception as e:
        print(f"Error generating AI response: {e}")
        return None

def analyze_message_intent(message, history):
    """Analyze user message intent and needs"""
    message_lower = message.lower()
    
    # Detect requests for resources
    needs_music = any(word in message_lower for word in ['music', 'song', 'playlist', 'listen'])
    needs_video = any(word in message_lower for word in ['video', 'watch', 'youtube'])
    needs_exercise = any(word in message_lower for word in ['exercise', 'breathing', 'meditation', 'relax'])
    needs_vr = any(word in message_lower for word in ['vr', 'game', 'immersive', 'therapy'])
    
    # Detect emotional keywords
    emotions = []
    if any(w in message_lower for w in ['anxious', 'anxiety', 'worried', 'nervous', 'panic']):
        emotions.append('anxiety')
    if any(w in message_lower for w in ['sad', 'depressed', 'down', 'lonely']):
        emotions.append('sadness')
    if any(w in message_lower for w in ['stress', 'stressed', 'overwhelmed']):
        emotions.append('stress')
    if any(w in message_lower for w in ['angry', 'frustrated', 'irritated']):
        emotions.append('anger')
    
    return {
        'needs_music': needs_music,
        'needs_video': needs_video,
        'needs_exercise': needs_exercise,
        'needs_vr': needs_vr,
        'emotions': emotions,
        'conversation_stage': 'greeting' if len(history) == 0 else 'conversation'
    }

def build_contextual_prompt(intent, emotion_context, assessment_context, history_length):
    """Build context-aware system prompt"""
    
    base_prompt = """You are a compassionate AI mental wellness companion. You provide personalized, 
empathetic support based on the user's current emotional state and mental health assessment.

CORE PRINCIPLES:
- Be warm, authentic, and genuinely caring
- Adapt to the user's emotional state
- Provide contextual recommendations (not templates)
- Never sound robotic or scripted
- Offer resources only when relevant to the conversation
- Ask psychological assessment questions NATURALLY during conversation (not all at once)
- Base follow-up questions on user's previous responses and emotional state

PSYCHOLOGICAL ASSESSMENT INTEGRATION:
During the conversation, naturally weave in assessment questions based on context:
- If user mentions stress/anxiety: Ask about sleep quality, physical symptoms
- If user mentions sadness/depression: Ask about energy levels, interest in activities
- If user shares work/school struggles: Ask about concentration, motivation
- If user mentions relationships: Ask about social support, connection with others
- If user mentions physical health: Ask about appetite, sleep patterns, exercise

Make these questions feel conversational, NOT like a formal questionnaire.
Examples of natural integration:
- "You mentioned feeling stressed. How have you been sleeping lately?"
- "It sounds like you're going through a lot. Do you have friends or family you can talk to?"
- "I hear that you're struggling with energy. Have you noticed changes in your appetite?"

"""
    
    if emotion_context:
        base_prompt += f"\nCURRENT EMOTIONAL STATE:\n{emotion_context}\n"
        base_prompt += """Use this emotion data to:
- Tailor your empathy and response style
- Ask relevant psychological assessment questions
- Provide appropriate support and interventions
"""
    
    if assessment_context:
        base_prompt += f"\nASSESSMENT CONTEXT:\n{assessment_context}\n"
    else:
        # If no assessment yet, encourage asking questions naturally
        base_prompt += "\n\nNOTE: The user hasn't completed a formal assessment. Gently explore their mental wellness through natural conversation questions.\n"
    
    if intent['conversation_stage'] == 'greeting':
        base_prompt += "\nThis is the start of the conversation. Greet warmly and ask how they're feeling today."
    elif history_length <= 5:
        base_prompt += "\nEarly in the conversation - Ask 1-2 gentle questions to understand their current state and what brought them here."
    
    # Add resource recommendations if requested
    if intent['needs_music'] or intent['needs_video']:
        base_prompt += "\n\nThe user is asking for music or video recommendations. Provide specific, contextual suggestions based on their emotional state and needs - NOT a generic template."
    
    if intent['needs_exercise'] or intent['needs_vr']:
        base_prompt += "\n\nThe user is interested in therapeutic exercises or VR therapy. Recommend specific activities from our VR therapy section (Solar System, Ocean Depths, Forest Sanctuary, Zen Garden, Mountain Peak, Aurora Borealis) that match their current needs."
    
    if intent['emotions']:
        base_prompt += f"\n\nThe user is expressing: {', '.join(intent['emotions'])}. Acknowledge these feelings with deep empathy, then ask a follow-up question to understand their experience better."
    
    return base_prompt

# ============================================================================
# API ROUTES - Psychological Assessment & Emotion Tracking
# ============================================================================

@app.route('/api/assessment/questions', methods=['GET'])
def get_assessment_questions():
    """Get psychological assessment questions"""
    try:
        questions = psychological_assessment.PsychologicalAssessment.get_questions()
        return jsonify({
            'success': True,
            'questions': questions
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/emotion/detect', methods=['POST'])
def detect_emotion_new():
    """Detect emotion from base64 image using pretrained model"""
    try:
        # Import utils module
        import utils
        
        data = request.get_json()
        image_data = data.get('image', '')
        session_id_param = data.get('sessionId', '')
        emotion_type = data.get('type', 'entry')  # 'entry' or 'exit'
        
        if not image_data:
            return jsonify({'success': False, 'error': 'No image provided'}), 400
        
        # Get emotion detector
        detector = utils.get_emotion_detector()
        
        # Process image
        result = detector.process_base64_image(image_data)
        
        if not result.get('success'):
            return jsonify({'success': False, 'error': result.get('error')}), 400
        
        # Get user and session IDs
        user_id = get_or_create_user_id()
        session_id = session_id_param or get_or_create_session_id()
        
        # Save to database based on type
        if emotion_type == 'entry':
            db.save_entry_emotion(
                user_id,
                session_id,
                result['emotion'],
                result['confidence'],
                result['probabilities']
            )
        elif emotion_type == 'exit':
            db.update_exit_emotion(
                session_id,
                result['emotion'],
                result['confidence'],
                result['probabilities']
            )
        
        return jsonify({
            'success': True,
            'emotion': result['emotion'],
            'confidence': result['confidence'],
            'probabilities': result['probabilities']
        })
        
    except Exception as e:
        print(f"Error in emotion detection: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analyze_emotion', methods=['POST'])
def analyze_emotion():
    """Analyze emotion from uploaded image (for camera.html)"""
    try:
        # Import utils module
        import utils
        
        # Check if image file is in request
        if 'image' not in request.files:
            return jsonify({'status': 'error', 'error': 'No image provided'}), 400
        
        file = request.files['image']
        
        # Read image file
        image_bytes = file.read()
        
        # Convert to base64
        import base64
        image_data = base64.b64encode(image_bytes).decode('utf-8')
        
        # Get emotion detector
        detector = utils.get_emotion_detector()
        
        # Process image
        result = detector.process_base64_image(image_data)
        
        if not result.get('success'):
            return jsonify({'status': 'error', 'error': result.get('error')}), 400
        
        # Return in format expected by camera.html
        return jsonify({
            'status': 'success',
            'emotion': result['emotion'],
            'confidence': result['confidence'],
            'all_emotions': result['probabilities']
        })
        
    except Exception as e:
        print(f"Error analyzing emotion: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/psychological-assessment', methods=['POST'])
def save_psychological_assessment():
    """Save initial psychological assessment from homepage modal"""
    try:
        data = request.get_json()
        response_data = data.get('response', {})
        timestamp = data.get('timestamp', datetime.now().isoformat())
        source = data.get('source', 'unknown')
        
        # Get user and session IDs
        user_id = get_or_create_user_id()
        session_id = get_or_create_session_id()
        
        # Handle both old single-question and new multi-question format
        if isinstance(response_data, str):
            # Old format - single text response
            response_text = response_data.strip()
            if not response_text:
                return jsonify({'success': False, 'error': 'Empty response'}), 400
            
            session['initial_psych_assessment'] = {
                'response': response_text,
                'timestamp': timestamp,
                'source': source
            }
            
            # Analyze emotion
            try:
                import sentiment_analysis
                emotion_analysis = sentiment_analysis.analyze_text_emotion(response_text)
                session['initial_emotion_state'] = emotion_analysis
            except Exception as e:
                print(f"Error analyzing initial emotion: {e}")
            
            print(f"✓ Psychological assessment saved for user {user_id}")
            print(f"  Response: {response_text[:100]}...")
            
        else:
            # New format - comprehensive stress assessment with 17 questions
            name = response_data.get('name', 'User')
            age_category = response_data.get('ageCategory', 'not_provided')
            captured_emotion = response_data.get('capturedEmotion', {})
            
            # Get all stress-related responses
            stress_score = float(response_data.get('stressScore', 1.5))
            stress_level = response_data.get('stressLevel', 'moderate')
            
            # Determine primary concerns based on responses
            concerns = []
            hopelessness = response_data.get('hopelessness', 'no')
            if hopelessness in ['often', 'frequently']:
                concerns.append('hopelessness - requires immediate attention')
            
            sleep_quality = response_data.get('sleepQuality', '')
            if sleep_quality in ['poor_sleep', 'severe_issues']:
                concerns.append('severe sleep issues')
            
            anxiety = response_data.get('anxiety', '')
            if anxiety in ['often', 'always']:
                concerns.append('persistent anxiety')
            
            social_withdrawal = response_data.get('socialWithdrawal', '')
            if social_withdrawal in ['mostly', 'completely']:
                concerns.append('social withdrawal')
            
            # Determine overall emotional state
            if stress_level == 'high' or hopelessness in ['often', 'frequently']:
                emotional_state = "struggling"
            elif stress_level == 'low':
                emotional_state = "positive"
            else:
                emotional_state = "neutral"
            
            # Create comprehensive assessment data
            assessment_summary = {
                'name': name,
                'age_category': age_category,
                'captured_emotion': captured_emotion,
                'stress_score': stress_score,
                'stress_level': stress_level,
                'emotional_state': emotional_state,
                'primary_concerns': concerns,
                'overwhelmed': response_data.get('overwhelmed', ''),
                'sleep_quality': sleep_quality,
                'irritation': response_data.get('irritation', ''),
                'focus_issues': response_data.get('focus', ''),
                'physical_symptoms': response_data.get('physicalSymptoms', ''),
                'anxiety_level': anxiety,
                'avoidance': response_data.get('avoidance', ''),
                'social_withdrawal': social_withdrawal,
                'coping_habits': response_data.get('copingHabits', ''),
                'problem_magnification': response_data.get('problemMagnification', ''),
                'stress_duration': response_data.get('stressDuration', ''),
                'stress_sources': response_data.get('stressSources', ''),
                'coping_strategies': response_data.get('copingStrategies', ''),
                'hopelessness': hopelessness,
                'timestamp': timestamp,
                'source': source
            }
            
            # Store in session
            session['initial_psych_assessment'] = assessment_summary
            
            # Store captured emotion separately if available
            if captured_emotion and captured_emotion.get('emotion'):
                session['initial_emotion_state'] = {
                    'emotion': captured_emotion.get('emotion'),
                    'confidence': captured_emotion.get('confidence'),
                    'source': 'facial_recognition',
                    'timestamp': captured_emotion.get('timestamp')
                }
            
            print(f"\n✓ Comprehensive Stress Assessment Saved")
            print(f"  User: {name} ({age_category})")
            print(f"  Emotional State: {emotional_state}")
            print(f"  Stress Level: {stress_level} (score: {stress_score:.2f}/3.0)")
            if captured_emotion and captured_emotion.get('emotion'):
                print(f"  Captured Emotion: {captured_emotion.get('emotion')} ({captured_emotion.get('confidence', 0)*100:.1f}%)")
            if concerns:
                print(f"  Primary Concerns: {', '.join(concerns)}")
            print(f"  Stress Sources: {response_data.get('stressSources', '')[:100]}...")
            print()
        
        return jsonify({
            'success': True,
            'message': 'Assessment saved successfully'
        })
        
    except Exception as e:
        print(f"Error saving psychological assessment: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/assessment/submit', methods=['POST'])
def submit_assessment_new():
    """Submit psychological assessment"""
    try:
        data = request.get_json()
        responses = data.get('responses', {})
        session_id_param = data.get('sessionId', '')
        
        # Convert string keys to integers
        responses = {int(k): int(v) for k, v in responses.items()}
        
        # Calculate scores
        scores = psychological_assessment.PsychologicalAssessment.calculate_scores(responses)
        
        # Store in session
        session['assessment_results'] = scores
        session['completed_assessment'] = True
        
        # Save to database
        user_id = get_or_create_user_id()
        session_id = session_id_param or get_or_create_session_id()
        
        if user_id:
            db.save_psychological_assessment(user_id, session_id, scores, responses)
        
        return jsonify({
            'success': True,
            'scores': scores
        })
        
    except Exception as e:
        print(f"Error submitting assessment: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/emotion/track', methods=['POST'])
def track_emotion():
    """Background emotion tracking endpoint - saves emotion data without popup"""
    try:
        data = request.get_json()
        session_id = data.get('sessionId', '')
        emotion = data.get('emotion', '')
        confidence = data.get('confidence', 0)
        timestamp_iso = data.get('timestamp', '')
        page = data.get('page', '')
        
        # Convert ISO 8601 timestamp to MySQL datetime format
        if timestamp_iso:
            try:
                # Parse ISO format and convert to MySQL format
                timestamp_iso = timestamp_iso.replace('Z', '+00:00')
                dt = datetime.fromisoformat(timestamp_iso)
                timestamp = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        user_id = get_or_create_user_id()
        
        if user_id:
            # Save emotion tracking data to database
            db.save_emotion_tracking(
                user_id=user_id,
                session_id=session_id,
                emotion=emotion,
                confidence=confidence,
                page=page,
                timestamp=timestamp
            )
        
        return jsonify({
            'success': True,
            'message': 'Emotion tracked successfully'
        })
        
    except Exception as e:
        print(f"Error tracking emotion: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """Chat with AI using emotion and assessment context"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        session_id_param = data.get('sessionId', '')
        context = data.get('context', {})
        
        if not message:
            return jsonify({'success': False, 'error': 'Empty message'}), 400
        
        session_id = session_id_param or get_or_create_session_id()
        user_id = get_or_create_user_id()
        
        # Get conversation history
        history = get_conversation_history(session_id)
        
        # Extract context
        current_emotion = context.get('emotion')
        assessment_data = context.get('assessment')
        conversation_history = context.get('conversationHistory', [])
        
        # Analyze text emotion using Hugging Face model
        text_emotion_data = None
        try:
            import sentiment_analysis
            text_emotion_data = sentiment_analysis.analyze_text_emotion(message)
            print(f"Text emotion detected: {text_emotion_data['emotion']} ({text_emotion_data['confidence']:.2%})")
            
            # Combine camera emotion with text emotion for better accuracy
            if not current_emotion:
                current_emotion = text_emotion_data
            elif text_emotion_data and text_emotion_data.get('confidence', 0) > 0.6:
                # If text emotion is confident, blend it with camera emotion
                current_emotion['text_emotion'] = text_emotion_data['emotion']
                current_emotion['text_confidence'] = text_emotion_data['confidence']
        except Exception as sentiment_error:
            print(f"Text emotion analysis error: {sentiment_error}")
        
        # Log all emotion data for debugging
        print(f"\n=== EMOTION DATA ===")
        print(f"Camera emotion: {current_emotion}")
        print(f"Text emotion: {text_emotion_data}")
        print(f"Assessment data: {assessment_data}")
        print(f"===================\n")
        
        # Add user message to history
        add_to_conversation(session_id, 'user', message)
        
        # Use Cohere API for intelligent responses (not just templates)
        try:
            response_text = get_contextual_ai_response(
                message,
                history,
                current_emotion,
                assessment_data
            )
            # If Cohere fails, fallback to empathetic response
            if not response_text:
                response_text = generate_empathetic_response(
                    message,
                    current_emotion,
                    assessment_data,
                    conversation_history
                )
        except Exception as cohere_error:
            print(f"Cohere error, falling back to empathetic response: {cohere_error}")
            # Fallback to template-based response
            response_text = generate_empathetic_response(
                message,
                current_emotion,
                assessment_data,
                conversation_history
            )
        
        # Add AI response to history
        add_to_conversation(session_id, 'assistant', response_text)
        
        # Save to database
        if user_id:
            try:
                db.save_chat_message(user_id, message, response_text, 'cohere')
            except Exception as e:
                print(f"Error saving chat message: {e}")
        
        return jsonify({
            'success': True,
            'response': response_text
        })
        
    except Exception as e:
        print(f"Error in chat: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

def generate_empathetic_response(message, emotion, assessment, history):
    """Generate empathetic response using context - includes dynamic psychological questions"""
    try:
        # Use empathetic_responses module
        generator = empathetic_responses.EmpatheticResponseGenerator()
        
        # Determine emotional state
        if emotion and isinstance(emotion, dict):
            emotion_name = emotion.get('emotion', 'neutral')
        else:
            emotion_name = 'neutral'
        
        # Map emotion names to empathetic response categories
        emotion_map = {
            'happy': 'happy',
            'sad': 'sad',
            'angry': 'angry',
            'fear': 'fearful',
            'neutral': 'neutral',
            'surprise': 'happy',
            'disgust': 'angry'
        }
        
        emotion_category = emotion_map.get(emotion_name, 'neutral')
        
        # Check if we should ask psychological assessment questions
        # Ask naturally during conversation, not as template
        conversation_count = len(history) if history else 0
        
        # Integrate psychological questions naturally into conversation
        psychological_prompts = [
            "By the way, how have you been sleeping lately? Sleep can really affect our mood.",
            "I'm curious, have you been experiencing any stress or anxiety recently?",
            "How would you describe your overall mood these days?",
            "Do you feel connected to friends or family, or have you been feeling more isolated?",
            "What brings you to chat with me today? I'm here to support you in whatever way helps.",
            "How have your energy levels been? Sometimes our bodies tell us what we need.",
            "Have you been able to do activities you usually enjoy, or has that been difficult?",
        ]
        
        # Naturally integrate assessment questions based on conversation flow
        response = generator.generate_response(
            user_message=message,
            detected_emotion=emotion_category,
            assessment_scores=assessment
        )
        
        # Add a psychological question occasionally (every 3-4 messages)
        if conversation_count > 0 and conversation_count % 3 == 0 and conversation_count < 15:
            import random
            psych_question = random.choice(psychological_prompts)
            response = f"{response}\n\n{psych_question}"
        
        return response
        
    except Exception as e:
        print(f"Error generating empathetic response: {e}")
        return "I'm here to listen and support you. Could you tell me more about what you're experiencing?"

# ============================================================================
# API ROUTES - Games Session Tracking
# ============================================================================

@app.route('/api/games/start', methods=['POST'])
def start_game_session():
    """Start a game session"""
    try:
        data = request.get_json()
        game_name = data.get('gameName', '')
        game_url = data.get('gameUrl', '')
        
        user_id = get_or_create_user_id()
        session_id = get_or_create_session_id()
        
        game_session_id = db.start_game_session(user_id, session_id, game_name, game_url)
        
        return jsonify({
            'success': True,
            'gameSessionId': game_session_id
        })
        
    except Exception as e:
        print(f"Error starting game session: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/games/end', methods=['POST'])
def end_game_session_route():
    """End a game session"""
    try:
        data = request.get_json()
        game_session_id = data.get('gameSessionId')
        duration = data.get('duration', 0)
        
        db.end_game_session(game_session_id, duration)
        
        return jsonify({
            'success': True,
            'message': 'Game session ended'
        })
        
    except Exception as e:
        print(f"Error ending game session: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/games/stats', methods=['GET'])
def get_game_stats():
    """Get user's game statistics"""
    try:
        user_id = get_or_create_user_id()
        
        sessions = db.get_game_sessions(user_id)
        
        # Calculate stats
        total_time = sum(s.get('duration_seconds', 0) for s in sessions)
        total_games = len(sessions)
        
        return jsonify({
            'success': True,
            'totalTime': total_time,
            'totalGames': total_games,
            'sessions': sessions
        })
        
    except Exception as e:
        print(f"Error getting game stats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/emotion-summary', methods=['GET'])
def get_emotion_summary_route():
    """Get emotion tracking summary"""
    try:
        user_id = get_or_create_user_id()
        session_id = request.args.get('sessionId', '')
        
        if session_id:
            # Get summary for specific session
            summaries = db.get_emotion_summary(user_id, limit=1)
            if summaries:
                summary = summaries[0]
                return jsonify({
                    'success': True,
                    'summary': summary
                })
        
        # Get all summaries
        summaries = db.get_emotion_summary(user_id, limit=10)
        
        return jsonify({
            'success': True,
            'summaries': summaries
        })
        
    except Exception as e:
        print(f"Error getting emotion summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/emotion/summary', methods=['GET'])
def get_emotion_summary_slash():
    """Get emotion tracking summary (alternative endpoint)"""
    try:
        user_id = get_or_create_user_id()
        session_id = request.args.get('sessionId', '')
        
        if session_id:
            # Get summary for specific session
            summaries = db.get_emotion_summary(user_id, limit=1)
            if summaries:
                summary = summaries[0]
                return jsonify({
                    'success': True,
                    'summary': summary
                })
        
        # Get all summaries
        summaries = db.get_emotion_summary(user_id, limit=10)
        
        return jsonify({
            'success': True,
            'summaries': summaries
        })
        
    except Exception as e:
        print(f"Error getting emotion summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard data for user"""
    try:
        user_id = get_or_create_user_id()
        
        # Get dashboard data from database
        dashboard_data = db.get_dashboard_data(user_id)
        
        if dashboard_data is None:
            # Return default data if none exists
            dashboard_data = {
                'total_sessions': 0,
                'total_chats': 0,
                'most_common_emotion': 'neutral',
                'emotion_distribution': {},
                'recent_emotions': [],
                'insights': []
            }
        
        return jsonify({
            'status': 'success',
            **dashboard_data
        })
        
    except Exception as e:
        print(f"Error getting dashboard data: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# API ROUTES - Session Summary
# ============================================================================

@app.route('/api/session/summary', methods=['GET'])
def get_session_summary():
    """
    Generate session summary when user is about to leave
    Shows: duration, chat interactions, VR experiences, psychological insights
    """
    try:
        session_id = get_or_create_session_id()
        
        # Get session data from sessionStorage (passed as query params)
        session_start = request.args.get('session_start')
        chat_duration = request.args.get('chat_duration', 0, type=int)
        message_count = request.args.get('message_count', 0, type=int)
        visited_vr = request.args.get('visited_vr_therapy', 'false') == 'true'
        vr_experience = request.args.get('vr_experience', '')
        vr_duration = request.args.get('vr_duration', 0, type=int)
        
        # Calculate total session duration
        if session_start:
            try:
                # Handle JavaScript ISO format with 'Z' timezone
                session_start = session_start.replace('Z', '+00:00')
                start_time = datetime.fromisoformat(session_start)
                total_duration = int((datetime.now() - start_time).total_seconds())
            except ValueError:
                # Fallback to chat duration if parsing fails
                total_duration = chat_duration
        else:
            total_duration = chat_duration
        
        # Get conversation history for insights
        history = get_conversation_history(session_id)
        
        # Generate psychological insights from conversation
        insights = []
        topics_discussed = set()
        
        for msg in history:
            if msg['role'] == 'user':
                content_lower = msg['content'].lower()
                if any(w in content_lower for w in ['anxious', 'anxiety', 'worried']):
                    topics_discussed.add('anxiety')
                if any(w in content_lower for w in ['sad', 'depressed', 'down']):
                    topics_discussed.add('depression')
                if any(w in content_lower for w in ['stress', 'overwhelmed']):
                    topics_discussed.add('stress')
                if any(w in content_lower for w in ['sleep', 'insomnia']):
                    topics_discussed.add('sleep')
                if any(w in content_lower for w in ['work', 'school', 'study']):
                    topics_discussed.add('work/school')
                if any(w in content_lower for w in ['relationship', 'family', 'friend']):
                    topics_discussed.add('relationships')
        
        if topics_discussed:
            insights.append(f"You discussed: {', '.join(topics_discussed)}")
        
        if message_count > 0:
            insights.append(f"Exchanged {message_count} messages with AI companion")
        
        if visited_vr and vr_experience:
            insights.append(f"Explored VR therapy: {vr_experience} ({vr_duration}s)")
        
        # Build summary
        summary = {
            'status': 'success',
            'session': {
                'duration': total_duration,
                'duration_formatted': format_duration(total_duration)
            },
            'chatbot': {
                'messages': message_count,
                'duration': chat_duration,
                'topics': list(topics_discussed)
            },
            'vr_therapy': {
                'visited': visited_vr,
                'experience': vr_experience,
                'duration': vr_duration
            },
            'insights': insights,
            'message': 'Thank you for using NeuroBloom. Your wellness journey matters to us.'
        }
        
        return jsonify(summary)
    
    except Exception as e:
        print(f"Error generating summary: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Could not generate summary',
            'error': str(e)
        }), 500

def format_duration(seconds):
    """Format duration in human-readable format"""
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours} hour{'s' if hours != 1 else ''} {minutes} minute{'s' if minutes != 1 else ''}"

# ============================================================================
# GAME AUTO-EXIT MONITORING
# ============================================================================

@app.route('/api/games/auto-exit', methods=['POST'])
def auto_exit_game():
    """Log when game is automatically exited (time limit or positive emotion)"""
    try:
        data = request.get_json()
        game_session_id = data.get('gameSessionId')
        reason = data.get('reason')  # 'time_limit' or 'positive_emotion'
        duration = data.get('duration', 0)
        
        user_id = get_or_create_user_id()
        
        # Update game session in database with auto-exit info
        db.end_game_session(game_session_id, duration)
        
        # Log auto-exit reason
        print(f"🎮 Game auto-exited")
        print(f"   Session ID: {game_session_id}")
        print(f"   Reason: {reason}, Duration: {duration}s")
        
        return jsonify({
            'success': True,
            'message': 'Auto-exit logged',
            'reason': reason
        })
        
    except Exception as e:
        print(f"Error logging auto-exit: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# RUN APP
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("  NeuroBloom - AI Mental Wellness Platform")
    print("="*70)
    emotion_status = "Ready" if emotion_detector else "Not available"
    print(f"\n✓ Pretrained Emotion Detection: {emotion_status}")
    print(f"✓ Psychological Assessment: Ready")
    print(f"✓ Session Tracking: Ready")
    print(f"✓ AI Chatbot: {'Ready' if Config.COHERE_API_KEY else 'Not configured'}")
    
    if not emotion_detector:
        print(f"\n⚠ Note: Place emotion_model.h5 in models/ folder to enable emotion detection")
    
    print(f"\n🌐 Starting server on http://localhost:5000")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
