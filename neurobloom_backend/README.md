# NeuroBloom - Mental Wellness Platform

**Professional AI-powered mental wellness platform with emotion detection, psychological assessment, and VR therapy.**

*Designed with calming, therapeutic aesthetics for mental health support.*

---

## ✨ Features

### 1. **Psychological Assessment**
- Evidence-based screening (PHQ-9, GAD-7, PSS elements)
- 5-question onboarding assessment
- Personalized wellness recommendations
- Real-time mood detection

### 2. **FER2013 Emotion Detection**
- Custom CNN trained on FER2013 dataset
- 7 emotion classifications (angry, disgust, fear, happy, neutral, sad, surprise)
- Session tracking with entry/exit emotion delta
- Real-time facial emotion analysis

### 3. **Contextual AI Chatbot**
- Cohere AI-powered empathetic responses
- Non-template, context-aware conversations
- Mental health-focused dialogue
- 24/7 support

### 4. **VR Therapy Games**
- Space exploration therapy with WASD controls
- Calming, immersive environments
- Guided relaxation experiences
- Fullscreen immersive mode

### 5. **Wellness Dashboard**
- Emotion history tracking
- Session statistics and trends
- Personalized insights

---

## 🎨 Design Philosophy

**Calming Color Palette:**
- Teal (`#26a69a`, `#00897b`) - Trust and tranquility
- Soft Mint (`#e0f2f1`, `#b2dfdb`) - Gentle, soothing backgrounds
- Ocean Blue (`#80cbc4`) - Peaceful, therapeutic accent

Professional mental health aesthetic without typical AI gradient designs.

---

## 📁 Project Structure

```
neurobloom_backend/
├── app.py                          # Main Flask application
├── fer2013_model.py                # FER2013 emotion detection CNN
├── psychological_assessment.py     # Assessment & emotion tracking
├── empathetic_responses.py         # AI chatbot responses
├── db.py                           # Database connection
├── setup_model.py                  # Interactive model setup helper
├── requirements.txt                # Dependencies
│
├── dataset/                        # FER2013 training data
│   ├── train/{emotion_folders}/
│   └── test/{emotion_folders}/
│
├── templates/                      # HTML templates
│   ├── assessment.html             # Psychological assessment UI
│   ├── space_therapy.html          # VR therapy game
│   ├── chatbot.html                # AI chatbot interface
│   └── dashboard.html              # Wellness dashboard
│
├── static/                         # CSS/JS assets
│   ├── css/
│   └── js/
│
├── tests/                          # Test files & training scripts
│   ├── test_*.py
│   └── train_fer2013_model.py
│
└── docs/                           # Documentation
    ├── QUICKSTART.md
    ├── IMPLEMENTATION_SUMMARY.md
    ├── MIGRATION_GUIDE.md
    └── README_UPGRADE.md
```

---

## 🚀 Quick Start

### Option 1: Quick Setup (Recommended)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run interactive model setup
python setup_model.py
```

The setup wizard will guide you through:
- Training your own FER2013 model (2-4 hours GPU)
- Downloading pre-trained weights
- Continuing without emotion detection

### Option 2: Manual Setup

#### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Configure Database
Create a `.env` file:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=neurobloom_db

COHERE_API_KEY=your_cohere_api_key
FLASK_DEBUG=True
```

#### 3. Initialize Database
```bash
mysql -u root -p < database_schema.sql
```

#### 4. Setup FER2013 Model

**Option A: Download Pre-trained Model**
- Find pre-trained FER2013 PyTorch models on GitHub
- Place `fer2013_model.pth` in root directory

**Option B: Train Your Own Model**
- Download FER2013 dataset from Kaggle
- Organize in `dataset/train/` and `dataset/test/`
- Run: `python tests/train_fer2013_model.py`
- Training time: 2-4 hours on GPU

**Option C: Skip Emotion Detection**
- System works without trained model
- Emotion detection features disabled

#### 5. Run Application
```bash
python app.py
```

Server starts at: **http://localhost:5000**

---

## 🎮 Routes & Features

- `/` - Homepage
- `/assessment` - Psychological assessment onboarding
- `/chatbot` - AI mental wellness chatbot
- `/space-therapy` - VR space exploration therapy
- `/dashboard` - Wellness tracking dashboard

### API Endpoints

- `POST /api/assessment/submit` - Submit psychological assessment
- `POST /api/emotion/detect` - Detect emotion from image
- `POST /api/session/start` - Start emotion tracking session
- `POST /api/session/end` - End session and calculate delta
- `POST /api/chat/message` - Send message to AI chatbot

---

## 📚 Documentation

Detailed guides available in `docs/` folder:

- **QUICKSTART.md** - Fast setup guide
- **IMPLEMENTATION_SUMMARY.md** - Feature details
- **MIGRATION_GUIDE.md** - Upgrade from older versions
- **README_UPGRADE.md** - Major update documentation

---

## 🛠️ Technology Stack

**Backend:**
- Flask 3.0.0
- MySQL 8.0+
- PyTorch 2.2.0
- OpenCV 4.8.1

**AI/ML:**
- FER2013 CNN (Custom 7-layer architecture)
- Cohere AI (command-r-08-2024)
- Haarcascade face detection

**Frontend:**
- HTML5/CSS3/JavaScript
- Canvas API for VR rendering
- Responsive design

---

## 📊 FER2013 Model Architecture

```
EmotionCNN:
├── Conv Block 1: 64 filters (3x3) + BatchNorm + ReLU + MaxPool + Dropout(0.25)
├── Conv Block 2: 128 filters (3x3) + BatchNorm + ReLU + MaxPool + Dropout(0.25)
├── Conv Block 3: 256 filters (3x3) + BatchNorm + ReLU + MaxPool + Dropout(0.25)
├── FC1: 512 units + BatchNorm + ReLU + Dropout(0.5)
├── FC2: 256 units + BatchNorm + ReLU + Dropout(0.5)
└── FC3: 7 units (output) + Softmax
```

**7 Emotions:** angry, disgust, fear, happy, neutral, sad, surprise

---

## 🧪 Testing

Run tests from `tests/` directory:

```bash
# Test emotion detection
python tests/test_emotion_system.py

# Test complete system
python tests/test_complete_emotion_system.py

# Quick system check
python tests/quick_test.py
```

---

## 🤝 Contributing

This is a hackathon prototype for NeuroBloom mental wellness platform. Focused on professional, calming design for mental health support.

---

## 📝 License

Prototype project - All rights reserved.

---

## 🆘 Troubleshooting

**Issue:** Model not loading
- Ensure `fer2013_model.pth` exists or train model
- Run `python setup_model.py` for guided setup

**Issue:** Database connection error
- Check `.env` file configuration
- Verify MySQL service is running
- Initialize database schema

**Issue:** Cohere API errors
- Verify `COHERE_API_KEY` in `.env`
- Check API quota at cohere.com

**Issue:** Import errors
- Run `pip install -r requirements.txt`
- Check Python version >= 3.8

---

**Built with ❤️ for mental wellness support**
