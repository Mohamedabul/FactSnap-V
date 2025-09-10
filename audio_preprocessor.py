"""
Audio preprocessing module for FactSnap-V
Handles noise reduction and audio enhancement for better transcription
"""

import numpy as np
import wave
import os
import tempfile
from scipy import signal
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")


class AudioPreprocessor:
    """
    Handles audio preprocessing including noise reduction and enhancement
    """
    
    def __init__(self):
        """
        Initialize the audio preprocessor
        """
        pass
    
    def read_wav_file(self, audio_path):
        """
        Read WAV file and return audio data and parameters
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            tuple: (audio_data, sample_rate, channels)
        """
        try:
            with wave.open(audio_path, 'rb') as wf:
                frames = wf.readframes(-1)
                sample_rate = wf.getframerate()
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                
                # Convert to numpy array
                if sample_width == 1:
                    dtype = np.uint8
                elif sample_width == 2:
                    dtype = np.int16
                elif sample_width == 4:
                    dtype = np.int32
                else:
                    raise ValueError(f"Unsupported sample width: {sample_width}")
                
                audio_data = np.frombuffer(frames, dtype=dtype)
                
                # Convert to mono if stereo
                if channels == 2:
                    audio_data = audio_data.reshape(-1, 2)
                    audio_data = np.mean(audio_data, axis=1).astype(dtype)
                    channels = 1
                
                return audio_data, sample_rate, channels
                
        except Exception as e:
            raise Exception(f"Error reading WAV file: {str(e)}")
    
    def write_wav_file(self, audio_data, sample_rate, output_path, channels=1):
        """
        Write audio data to WAV file
        
        Args:
            audio_data (np.array): Audio data
            sample_rate (int): Sample rate
            output_path (str): Output file path
            channels (int): Number of channels
        """
        try:
            # Ensure audio data is in the correct format
            if audio_data.dtype != np.int16:
                # Normalize and convert to int16
                if audio_data.dtype in [np.float32, np.float64]:
                    audio_data = np.clip(audio_data, -1.0, 1.0)
                    audio_data = (audio_data * 32767).astype(np.int16)
                else:
                    audio_data = audio_data.astype(np.int16)
            
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(channels)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(sample_rate)
                wf.writeframes(audio_data.tobytes())
                
        except Exception as e:
            raise Exception(f"Error writing WAV file: {str(e)}")
    
    def apply_high_pass_filter(self, audio_data, sample_rate, cutoff_freq=300):
        """
        Apply high-pass filter to remove low-frequency noise
        
        Args:
            audio_data (np.array): Audio data
            sample_rate (int): Sample rate
            cutoff_freq (int): Cutoff frequency in Hz
            
        Returns:
            np.array: Filtered audio data
        """
        try:
            # Normalize cutoff frequency
            nyquist = sample_rate / 2
            normalized_cutoff = cutoff_freq / nyquist
            
            # Design high-pass filter
            b, a = signal.butter(4, normalized_cutoff, btype='high')
            
            # Apply filter
            filtered_audio = signal.filtfilt(b, a, audio_data.astype(np.float64))
            
            return filtered_audio.astype(audio_data.dtype)
            
        except Exception as e:
            print(f"Warning: High-pass filter failed: {str(e)}")
            return audio_data
    
    def apply_noise_gate(self, audio_data, threshold_db=-40, ratio=10):
        """
        Apply noise gate to reduce background noise
        
        Args:
            audio_data (np.array): Audio data
            threshold_db (float): Threshold in dB below which audio is attenuated
            ratio (float): Attenuation ratio
            
        Returns:
            np.array: Processed audio data
        """
        try:
            # Convert to float for processing
            audio_float = audio_data.astype(np.float64)
            
            # Calculate RMS for each frame
            frame_size = 1024
            hop_size = 512
            
            processed_audio = audio_float.copy()
            
            for i in range(0, len(audio_float) - frame_size, hop_size):
                frame = audio_float[i:i + frame_size]
                
                # Calculate RMS level
                rms = np.sqrt(np.mean(frame**2))
                
                # Convert to dB
                if rms > 0:
                    rms_db = 20 * np.log10(rms / np.max(np.abs(audio_float)))
                else:
                    rms_db = -100
                
                # Apply gate
                if rms_db < threshold_db:
                    attenuation = 1.0 / ratio
                    processed_audio[i:i + frame_size] *= attenuation
            
            return processed_audio.astype(audio_data.dtype)
            
        except Exception as e:
            print(f"Warning: Noise gate failed: {str(e)}")
            return audio_data
    
    def normalize_audio(self, audio_data, target_peak=0.8):
        """
        Normalize audio to optimal level
        
        Args:
            audio_data (np.array): Audio data
            target_peak (float): Target peak level (0.0 to 1.0)
            
        Returns:
            np.array: Normalized audio data
        """
        try:
            # Convert to float for processing
            audio_float = audio_data.astype(np.float64)
            
            # Find current peak
            current_peak = np.max(np.abs(audio_float))
            
            if current_peak > 0:
                # Calculate normalization factor
                max_value = np.iinfo(audio_data.dtype).max
                target_value = max_value * target_peak
                normalization_factor = target_value / current_peak
                
                # Apply normalization
                normalized_audio = audio_float * normalization_factor
                
                # Clip to prevent overflow
                normalized_audio = np.clip(normalized_audio, 
                                         np.iinfo(audio_data.dtype).min,
                                         np.iinfo(audio_data.dtype).max)
                
                return normalized_audio.astype(audio_data.dtype)
            else:
                return audio_data
                
        except Exception as e:
            print(f"Warning: Audio normalization failed: {str(e)}")
            return audio_data
    
    def enhance_speech(self, audio_data, sample_rate):
        """
        Apply speech enhancement techniques
        
        Args:
            audio_data (np.array): Audio data
            sample_rate (int): Sample rate
            
        Returns:
            np.array: Enhanced audio data
        """
        try:
            # Apply high-pass filter to remove low-frequency noise
            enhanced_audio = self.apply_high_pass_filter(audio_data, sample_rate, cutoff_freq=200)
            
            # Apply noise gate to reduce background noise
            enhanced_audio = self.apply_noise_gate(enhanced_audio, threshold_db=-35, ratio=8)
            
            # Normalize audio level
            enhanced_audio = self.normalize_audio(enhanced_audio, target_peak=0.85)
            
            return enhanced_audio
            
        except Exception as e:
            print(f"Warning: Speech enhancement failed: {str(e)}")
            return audio_data
    
    def preprocess_audio_file(self, input_path, output_path=None):
        """
        Preprocess audio file for better transcription
        
        Args:
            input_path (str): Path to input audio file
            output_path (str): Path for output file (None for temp file)
            
        Returns:
            str: Path to preprocessed audio file
        """
        try:
            print(f"Preprocessing audio file: {input_path}")
            
            # Read audio file
            audio_data, sample_rate, channels = self.read_wav_file(input_path)
            
            # Apply speech enhancement
            enhanced_audio = self.enhance_speech(audio_data, sample_rate)
            
            # Create output path if not provided
            if output_path is None:
                temp_dir = tempfile.gettempdir()
                timestamp = os.path.basename(input_path).split('.')[0]
                output_path = os.path.join(temp_dir, f"enhanced_{timestamp}.wav")
            
            # Write enhanced audio
            self.write_wav_file(enhanced_audio, sample_rate, output_path, channels)
            
            print(f"Audio preprocessing completed: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Warning: Audio preprocessing failed: {str(e)}")
            # Return original file if preprocessing fails
            return input_path
    
    def add_silence_padding(self, audio_data, sample_rate, padding_seconds=0.5):
        """
        Add silence padding to beginning and end of audio
        
        Args:
            audio_data (np.array): Audio data
            sample_rate (int): Sample rate
            padding_seconds (float): Padding duration in seconds
            
        Returns:
            np.array: Audio data with padding
        """
        try:
            padding_samples = int(padding_seconds * sample_rate)
            silence = np.zeros(padding_samples, dtype=audio_data.dtype)
            
            # Add padding to beginning and end
            padded_audio = np.concatenate([silence, audio_data, silence])
            
            return padded_audio
            
        except Exception as e:
            print(f"Warning: Silence padding failed: {str(e)}")
            return audio_data


def test_audio_preprocessor():
    """
    Test function for the AudioPreprocessor class
    """
    try:
        processor = AudioPreprocessor()
        
        # Test with a sample audio file if available
        sample_files = ["sample.wav", "test.wav", "audio.wav"]
        
        for sample_file in sample_files:
            if os.path.exists(sample_file):
                print(f"Testing with: {sample_file}")
                
                # Preprocess the file
                enhanced_path = processor.preprocess_audio_file(sample_file)
                print(f"Enhanced audio saved to: {enhanced_path}")
                
                # Compare file sizes
                original_size = os.path.getsize(sample_file)
                enhanced_size = os.path.getsize(enhanced_path)
                print(f"Original: {original_size:,} bytes")
                print(f"Enhanced: {enhanced_size:,} bytes")
                
                return
        
        print("No sample audio files found for testing")
        print("AudioPreprocessor initialized successfully!")
        
    except Exception as e:
        print(f"Error in test: {str(e)}")


if __name__ == "__main__":
    test_audio_preprocessor()
