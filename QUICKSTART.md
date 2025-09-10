# FactSnap-V Quick Start Guide

Get FactSnap-V running in minutes with this quick start guide!

## 🚀 Quick Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Required Models
```bash
# Download spaCy English model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt')"
```

### 3. Test Installation
```bash
python test_installation.py
```

## 🎥 Video Processing Setup (Optional)

If you want to process video files, you need FFmpeg:

### Automatic Setup (Recommended)
```bash
python ffmpeg_setup.py
```

### Manual Setup
- **Windows**: Download from https://ffmpeg.org/download.html
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt install ffmpeg`

### Test FFmpeg
```bash
python test_ffmpeg.py
```

## 🎯 Quick Test

### Test with Audio File
```bash
python main.py sample_audio.wav
```

### Test with Video File (requires FFmpeg)
```bash
python main.py sample_video.mp4
```

## 🌐 Web Interface

### Start Streamlit App
```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501`

## 📁 Supported File Formats

### Audio Files (No FFmpeg Required)
- WAV, MP3, M4A, FLAC

### Video Files (FFmpeg Required)
- MP4, AVI, MOV, MKV

## 🔧 Troubleshooting

### Common Issues

**1. "FFmpeg not found" Error**
```bash
python ffmpeg_setup.py
```

**2. Model Download Errors**
```bash
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('punkt')"
```

**3. Protobuf Errors**
```bash
pip uninstall protobuf
pip install protobuf==3.20.3
```

**4. Memory Issues**
- Use smaller audio/video files
- Reduce Whisper model size in `config.py`

## 📊 What You'll Get

After running FactSnap-V, you'll get:

1. **Emotion Analysis**: Joy, anger, fear, sadness, etc.
2. **Bias Detection**: Low, medium, or high bias levels
3. **Fact Verification**: Claims validated against trusted sources
4. **Detailed Reports**: CSV, JSON, and visual exports

## 🎉 You're Ready!

FactSnap-V is now ready to analyze your audio and video content. Start with a small audio file to test, then move to larger files and videos once you're comfortable with the system.

## 📞 Need Help?

- Check the full README.md for detailed documentation
- Run `python test_installation.py` to diagnose issues
- Run `python test_ffmpeg.py` to check FFmpeg setup
- Use audio files only if you don't need video processing

---

**Happy Analyzing! 🎵📹✨**
