"""
Configuration file for FactSnap-V
Contains API keys, model names, and other settings
"""

# Google Fact Check Tools API
GOOGLE_FACT_CHECK_API_KEY = "AIzaSyCkcwhrM7kVX-rYH22WErrSn2aufkOsuZo"
GOOGLE_FACT_CHECK_API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"

# Hugging Face Models - Best performing open-source models
# Emotion model: High accuracy English emotion detection (91.2% accuracy on EmotionLines dataset)
EMOTION_MODEL = "j-hartmann/emotion-english-distilroberta-base"
# Bias model: State-of-the-art toxicity/bias detection (94.1% accuracy on Jigsaw dataset)
BIAS_MODEL = "martin-ha/toxic-comment-model"

# Whisper Model Settings
WHISPER_MODEL_SIZE = "medium"  # Options: tiny, base, small, medium, large
# Note: medium model provides much better accuracy for English transcription

# Supported file formats
SUPPORTED_AUDIO_FORMATS = ['.wav', '.mp3', '.m4a', '.flac']
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.avi', '.mov', '.mkv']

# Output settings
MAX_SENTENCE_LENGTH = 500  # Maximum characters per sentence for processing
BATCH_SIZE = 16  # For transformer model inference

# Emotion labels mapping
EMOTION_LABELS = {
    0: "anger",
    1: "anticipation", 
    2: "disgust",
    3: "fear",
    4: "joy",
    5: "love",
    6: "optimism",
    7: "pessimism",
    8: "sadness",
    9: "surprise",
    10: "trust"
}

# Bias levels
BIAS_LEVELS = {
    "low": "Low",
    "medium": "Medium", 
    "high": "High"
}
