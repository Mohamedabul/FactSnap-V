"""
Speech-to-text module for FactSnap-V
Uses OpenAI Whisper for local speech-to-text conversion
"""

import whisper
import os
import warnings
from config import WHISPER_MODEL_SIZE
try:
    from audio_preprocessor import AudioPreprocessor
except ImportError:
    print("Warning: Audio preprocessor not available. Install scipy for audio enhancement.")
    AudioPreprocessor = None

# Suppress warnings
warnings.filterwarnings("ignore")


class SpeechToText:
    """
    Handles speech-to-text conversion using OpenAI Whisper
    """
    
    def __init__(self, model_size=WHISPER_MODEL_SIZE, enable_preprocessing=True):
        """
        Initialize the Whisper model
        
        Args:
            model_size (str): Size of the Whisper model to use
            enable_preprocessing (bool): Enable audio preprocessing for better quality
        """
        self.model_size = model_size
        self.model = None
        self.enable_preprocessing = enable_preprocessing and AudioPreprocessor is not None
        
        # Initialize audio preprocessor if available
        if self.enable_preprocessing:
            self.audio_preprocessor = AudioPreprocessor()
            print("Audio preprocessing enabled for better transcription quality")
        else:
            self.audio_preprocessor = None
            if enable_preprocessing and AudioPreprocessor is None:
                print("Warning: Audio preprocessing requested but not available")
        
        self._load_model()
    
    def _load_model(self):
        """
        Load the Whisper model for offline use
        """
        try:
            print(f"Loading Whisper model ({self.model_size})...")
            self.model = whisper.load_model(self.model_size)
            print("Whisper model loaded successfully!")
        except Exception as e:
            raise Exception(f"Error loading Whisper model: {str(e)}")
    
    def transcribe_audio(self, audio_path, language=None):
        """
        Transcribe audio file to text
        
        Args:
            audio_path (str): Path to the audio file
            language (str): Language code (optional, auto-detect if None)
            
        Returns:
            dict: Transcription result containing text and segments
        """
        # Convert to absolute path and normalize
        audio_path = os.path.abspath(audio_path)
        print(f"Attempting to transcribe: {audio_path}")
        
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Check file size
        file_size = os.path.getsize(audio_path)
        print(f"File size: {file_size:,} bytes")
        
        if file_size == 0:
            raise Exception("Audio file is empty")
        
        if self.model is None:
            raise Exception("Whisper model not loaded")
        
        try:
            # Preprocess audio if enabled and available
            processed_audio_path = audio_path
            if self.enable_preprocessing and self.audio_preprocessor and audio_path.lower().endswith('.wav'):
                try:
                    processed_audio_path = self.audio_preprocessor.preprocess_audio_file(audio_path)
                except Exception as e:
                    print(f"Audio preprocessing failed, using original audio: {str(e)}")
                    processed_audio_path = audio_path
            
            print("Transcribing audio...")
            
            # Try to load and transcribe the audio file
            # Use optimized parameters for better English transcription
            result = self.model.transcribe(
                processed_audio_path,
                language=language if language else "en",  # Default to English
                task="transcribe",
                verbose=False,
                fp16=False,  # Disable fp16 to avoid potential issues
                temperature=0.0,  # Use deterministic decoding for consistency
                beam_size=5,  # Use beam search for better accuracy
                best_of=5,  # Consider multiple candidates
                patience=1.0,  # Balance between speed and accuracy
                condition_on_previous_text=True,  # Use context for better accuracy
                initial_prompt="Transcribe the following English speech accurately:"  # Guide the model
            )
            
            # Clean up preprocessed file if it's different from original
            if processed_audio_path != audio_path and os.path.exists(processed_audio_path):
                try:
                    os.remove(processed_audio_path)
                except:
                    pass  # Ignore cleanup errors
            
            print("Transcription completed!")
            
            # Return clean result
            return {
                'text': result['text'].strip(),
                'segments': result['segments'],
                'language': result['language']
            }
            
        except Exception as e:
            print(f"Transcription error details: {str(e)}")
            print(f"Audio file exists: {os.path.exists(audio_path)}")
            print(f"Audio file readable: {os.access(audio_path, os.R_OK)}")
            raise Exception(f"Error transcribing audio: {str(e)}")
    
    def get_transcript_with_timestamps(self, audio_path, language=None):
        """
        Get transcript with timestamp information
        
        Args:
            audio_path (str): Path to the audio file
            language (str): Language code (optional)
            
        Returns:
            list: List of segments with text and timestamps
        """
        result = self.transcribe_audio(audio_path, language)
        
        segments = []
        for segment in result['segments']:
            segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip()
            })
        
        return segments
    
    def get_clean_transcript(self, audio_path, language=None):
        """
        Get clean transcript text without timestamps
        
        Args:
            audio_path (str): Path to the audio file
            language (str): Language code (optional)
            
        Returns:
            str: Clean transcript text
        """
        result = self.transcribe_audio(audio_path, language)
        return result['text']


def test_speech_to_text():
    """
    Test function for the SpeechToText class
    """
    try:
        # Initialize speech-to-text
        stt = SpeechToText()
        
        # Test with a sample audio file (if available)
        sample_audio = "sample.wav"
        
        if os.path.exists(sample_audio):
            print(f"Testing with audio file: {sample_audio}")
            
            # Get transcript
            transcript = stt.get_clean_transcript(sample_audio)
            print(f"Transcript: {transcript}")
            
            # Get segments with timestamps
            segments = stt.get_transcript_with_timestamps(sample_audio)
            print(f"Number of segments: {len(segments)}")
            
        else:
            print("No sample audio file found for testing")
            print("SpeechToText class initialized successfully!")
            
    except Exception as e:
        print(f"Error in test: {str(e)}")


if __name__ == "__main__":
    test_speech_to_text()
