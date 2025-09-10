"""
Real-time audio module for FactSnap-V
Handles live microphone recording and real-time analysis
"""

import pyaudio
import wave
import threading
import time
import os
import tempfile
import numpy as np
from datetime import datetime
import queue


class RealTimeAudioRecorder:
    """
    Handles real-time audio recording from microphone
    """
    
    def __init__(self, sample_rate=44100, chunk_size=4096, channels=1):
        """
        Initialize the real-time audio recorder
        
        Args:
            sample_rate (int): Sample rate for recording (44.1kHz for high quality)
            chunk_size (int): Audio chunk size (larger chunks for better quality)
            channels (int): Number of audio channels (1 for mono)
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.format = pyaudio.paInt16
        
        self.audio = None
        self.stream = None
        self.is_recording = False
        self.audio_data = []
        self.audio_queue = queue.Queue()
        
        self._initialize_audio()
    
    def _initialize_audio(self):
        """
        Initialize PyAudio
        """
        try:
            self.audio = pyaudio.PyAudio()
            
            # Check available devices
            device_count = self.audio.get_device_count()
            print(f"Available audio devices: {device_count}")
            
            # Find default input device
            default_device = self.audio.get_default_input_device_info()
            print(f"Default input device: {default_device['name']}")
            
        except Exception as e:
            raise Exception(f"Error initializing audio: {str(e)}")
    
    def list_audio_devices(self):
        """
        List available audio input devices
        
        Returns:
            list: List of audio device information
        """
        devices = []
        
        for i in range(self.audio.get_device_count()):
            device_info = self.audio.get_device_info_by_index(i)
            if device_info['maxInputChannels'] > 0:  # Input device
                devices.append({
                    'index': i,
                    'name': device_info['name'],
                    'channels': device_info['maxInputChannels'],
                    'sample_rate': device_info['defaultSampleRate']
                })
        
        return devices
    
    def start_recording(self, device_index=None):
        """
        Start recording audio from microphone immediately
        
        Args:
            device_index (int): Specific device index to use (None for default)
        """
        if self.is_recording:
            print("Already recording!")
            return
        
        try:
            # Reset audio data
            self.audio_data = []
            
            # Clear the audio queue
            while not self.audio_queue.empty():
                try:
                    self.audio_queue.get_nowait()
                except:
                    break
            
            # Set recording flag before opening stream for immediate capture
            self.is_recording = True
            
            # Open and start audio stream in one step
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback,
                start=True  # Start immediately when opened
            )
            
            print("🔴 Recording started immediately!")
            
        except Exception as e:
            self.is_recording = False
            raise Exception(f"Error starting recording: {str(e)}")
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """
        Callback function for audio stream
        """
        if self.is_recording:
            self.audio_data.append(in_data)
            self.audio_queue.put(in_data)
        
        return (in_data, pyaudio.paContinue)
    
    def stop_recording(self):
        """
        Stop recording and return recorded audio
        
        Returns:
            str: Path to the saved audio file
        """
        if not self.is_recording:
            print("Not currently recording!")
            return None
        
        try:
            self.is_recording = False
            
            # Stop and close stream
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            
            if not self.audio_data:
                print("No audio data recorded!")
                return None
            
            # Save recorded audio to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_dir = tempfile.gettempdir()
            output_path = os.path.join(temp_dir, f"realtime_recording_{timestamp}.wav")
            
            # Write WAV file
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.audio_data))
            
            # Verify file was created
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                duration = len(self.audio_data) * self.chunk_size / self.sample_rate
                print(f"Recording saved: {output_path}")
                print(f"Duration: {duration:.2f} seconds, Size: {file_size:,} bytes")
                return output_path
            else:
                raise Exception("Failed to save recording")
            
        except Exception as e:
            raise Exception(f"Error stopping recording: {str(e)}")
    
    def get_audio_level(self):
        """
        Get current audio level for visual feedback
        
        Returns:
            float: Audio level (0.0 to 1.0)
        """
        if not self.audio_queue.empty():
            try:
                # Get latest audio chunk
                audio_chunk = self.audio_queue.get_nowait()
                
                # Convert to numpy array and calculate RMS
                audio_np = np.frombuffer(audio_chunk, dtype=np.int16)
                rms = np.sqrt(np.mean(audio_np**2))
                
                # Normalize to 0-1 range
                normalized_level = min(rms / 10000, 1.0)
                return normalized_level
                
            except queue.Empty:
                pass
        
        return 0.0
    
    def cleanup(self):
        """
        Clean up audio resources
        """
        try:
            if self.is_recording:
                self.stop_recording()
            
            if self.stream:
                self.stream.close()
            
            if self.audio:
                self.audio.terminate()
            
            print("Audio resources cleaned up")
            
        except Exception as e:
            print(f"Error during cleanup: {str(e)}")


class RealTimeAnalyzer:
    """
    Handles real-time analysis of recorded audio
    """
    
    def __init__(self, factsnap_app=None):
        """
        Initialize real-time analyzer
        
        Args:
            factsnap_app: Instance of FactSnapV for analysis
        """
        self.factsnap_app = factsnap_app
        self.recorder = None
    
    def initialize_recorder(self):
        """
        Initialize the audio recorder
        
        Returns:
            RealTimeAudioRecorder: Initialized recorder instance
        """
        try:
            self.recorder = RealTimeAudioRecorder()
            return self.recorder
        except Exception as e:
            raise Exception(f"Error initializing recorder: {str(e)}")
    
    def record_and_analyze(self, duration_seconds=None, device_index=None, extract_claims=True):
        """
        Record audio for specified duration and analyze
        
        Args:
            duration_seconds (float): Recording duration (None for manual stop)
            device_index (int): Audio device index
            extract_claims (bool): Whether to extract and verify facts
            
        Returns:
            dict: Analysis results
        """
        if not self.recorder:
            self.initialize_recorder()
        
        if not self.factsnap_app:
            raise Exception("FactSnapV app not initialized")
        
        try:
            print("Starting real-time recording and analysis...")
            
            # Start recording
            self.recorder.start_recording(device_index)
            
            if duration_seconds:
                print(f"Recording for {duration_seconds} seconds...")
                time.sleep(duration_seconds)
                audio_path = self.recorder.stop_recording()
            else:
                print("Recording... (call stop_recording() to finish)")
                return self.recorder  # Return recorder for manual control
            
            if not audio_path:
                raise Exception("No audio was recorded")
            
            # Analyze the recorded audio
            print("Analyzing recorded audio...")
            results = self.factsnap_app.analyze_file(audio_path, extract_claims=extract_claims)
            
            # Add real-time specific metadata
            results['recording_info'] = {
                'recording_type': 'real_time',
                'duration_seconds': duration_seconds,
                'device_used': device_index,
                'audio_file': audio_path
            }
            
            return results
            
        except Exception as e:
            raise Exception(f"Error in real-time analysis: {str(e)}")
        
        finally:
            # Cleanup
            if self.recorder and self.recorder.is_recording:
                self.recorder.stop_recording()
    
    def record_and_analyze_with_progress(self, duration_seconds=None, device_index=None, extract_claims=True, progress_callback=None):
        """
        Record audio for specified duration and analyze with progress updates
        
        Args:
            duration_seconds (float): Recording duration (None for manual stop)
            device_index (int): Audio device index
            extract_claims (bool): Whether to extract and verify facts
            progress_callback (callable): Callback function for progress updates (0.0 to 1.0)
            
        Returns:
            dict: Analysis results
        """
        if not self.recorder:
            self.initialize_recorder()
        
        if not self.factsnap_app:
            raise Exception("FactSnapV app not initialized")
        
        try:
            print("Starting immediate real-time recording and analysis...")
            
            # Start recording immediately
            self.recorder.start_recording(device_index)
            print("🎤 Recording started immediately!")
            
            if duration_seconds:
                # Update progress during recording
                recording_start = time.time()
                
                while time.time() - recording_start < duration_seconds:
                    elapsed = time.time() - recording_start
                    progress = min(elapsed / duration_seconds, 1.0)
                    
                    if progress_callback:
                        progress_callback(progress * 0.8)  # Reserve 20% for analysis
                    
                    time.sleep(0.1)  # Update every 100ms
                
                audio_path = self.recorder.stop_recording()
                print("🎤 Recording completed!")
            else:
                print("Recording... (call stop_recording() to finish)")
                return self.recorder  # Return recorder for manual control
            
            if not audio_path:
                raise Exception("No audio was recorded")
            
            # Update progress for analysis phase
            if progress_callback:
                progress_callback(0.8)
            
            # Analyze the recorded audio
            print("📊 Analyzing recorded audio...")
            results = self.factsnap_app.analyze_file(audio_path, extract_claims=extract_claims)
            
            # Final progress update
            if progress_callback:
                progress_callback(1.0)
            
            # Add real-time specific metadata
            results['recording_info'] = {
                'recording_type': 'real_time_immediate',
                'duration_seconds': duration_seconds,
                'device_used': device_index,
                'audio_file': audio_path
            }
            
            print("✅ Analysis completed successfully!")
            return results
            
        except Exception as e:
            raise Exception(f"Error in real-time analysis with progress: {str(e)}")
        
        finally:
            # Cleanup
            if self.recorder and self.recorder.is_recording:
                self.recorder.stop_recording()
    
    def get_available_devices(self):
        """
        Get list of available audio input devices
        
        Returns:
            list: List of audio devices
        """
        if not self.recorder:
            self.initialize_recorder()
        
        return self.recorder.list_audio_devices()
    
    def cleanup(self):
        """
        Clean up resources
        """
        if self.recorder:
            self.recorder.cleanup()


class StreamingAnalyzer:
    """
    Handles streaming analysis with live feedback
    """
    
    def __init__(self, factsnap_app=None, chunk_duration=5.0):
        """
        Initialize streaming analyzer
        
        Args:
            factsnap_app: Instance of FactSnapV for analysis
            chunk_duration (float): Duration of each analysis chunk in seconds
        """
        self.factsnap_app = factsnap_app
        self.chunk_duration = chunk_duration
        self.recorder = None
        self.is_streaming = False
        self.analysis_results = []
        self.current_chunk = 0
    
    def start_streaming_analysis(self, device_index=None, extract_claims=False):
        """
        Start streaming analysis with live updates
        
        Args:
            device_index (int): Audio device index
            extract_claims (bool): Whether to extract facts (disabled for performance)
            
        Returns:
            generator: Yields analysis results as they become available
        """
        if not self.factsnap_app:
            raise Exception("FactSnapV app not initialized")
        
        self.recorder = RealTimeAudioRecorder()
        self.is_streaming = True
        self.analysis_results = []
        self.current_chunk = 0
        
        try:
            print("Starting streaming analysis...")
            self.recorder.start_recording(device_index)
            
            while self.is_streaming:
                # Record for chunk duration
                time.sleep(self.chunk_duration)
                
                if not self.is_streaming:
                    break
                
                # Get current audio data
                if self.recorder.audio_data:
                    # Save current chunk
                    chunk_path = self._save_current_chunk()
                    
                    if chunk_path:
                        # Analyze chunk
                        try:
                            chunk_results = self.factsnap_app.analyze_file(
                                chunk_path, 
                                extract_claims=extract_claims
                            )
                            
                            chunk_results['chunk_info'] = {
                                'chunk_number': self.current_chunk,
                                'timestamp': datetime.now().isoformat(),
                                'duration': self.chunk_duration
                            }
                            
                            self.analysis_results.append(chunk_results)
                            yield chunk_results
                            
                        except Exception as e:
                            print(f"Error analyzing chunk {self.current_chunk}: {str(e)}")
                        
                        finally:
                            # Cleanup chunk file
                            try:
                                os.remove(chunk_path)
                            except:
                                pass
                
                self.current_chunk += 1
        
        finally:
            self.stop_streaming_analysis()
    
    def _save_current_chunk(self):
        """
        Save current audio chunk to temporary file
        
        Returns:
            str: Path to saved chunk file
        """
        try:
            if not self.recorder.audio_data:
                return None
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_dir = tempfile.gettempdir()
            chunk_path = os.path.join(temp_dir, f"chunk_{self.current_chunk}_{timestamp}.wav")
            
            # Write WAV file
            with wave.open(chunk_path, 'wb') as wf:
                wf.setnchannels(self.recorder.channels)
                wf.setsampwidth(self.recorder.audio.get_sample_size(self.recorder.format))
                wf.setframerate(self.recorder.sample_rate)
                wf.writeframes(b''.join(self.recorder.audio_data))
            
            # Clear audio data for next chunk
            self.recorder.audio_data = []
            
            return chunk_path
            
        except Exception as e:
            print(f"Error saving chunk: {str(e)}")
            return None
    
    def stop_streaming_analysis(self):
        """
        Stop streaming analysis
        
        Returns:
            list: All analysis results from streaming session
        """
        self.is_streaming = False
        
        if self.recorder:
            self.recorder.cleanup()
        
        print(f"Streaming analysis stopped. Processed {len(self.analysis_results)} chunks.")
        return self.analysis_results
    
    def get_combined_results(self):
        """
        Combine all streaming results into a single analysis
        
        Returns:
            dict: Combined analysis results
        """
        if not self.analysis_results:
            return {}
        
        # Combine all transcripts
        combined_transcript = ""
        all_sentences = []
        all_emotion_results = []
        all_bias_results = []
        all_fact_results = []
        
        total_duration = 0
        
        for chunk_result in self.analysis_results:
            # Combine transcripts
            chunk_transcript = chunk_result['transcript']['text']
            combined_transcript += chunk_transcript + " "
            
            # Combine sentences
            chunk_sentences = chunk_result['transcript']['sentences']
            all_sentences.extend(chunk_sentences)
            
            # Combine analysis results
            all_emotion_results.extend(chunk_result['emotion_analysis']['results'])
            all_bias_results.extend(chunk_result['bias_analysis']['results'])
            all_fact_results.extend(chunk_result['fact_verification']['results'])
            
            # Add duration
            total_duration += chunk_result['chunk_info']['duration']
        
        # Calculate combined summaries
        if self.factsnap_app:
            emotion_summary = self.factsnap_app.emotion_detector.get_emotion_summary(all_emotion_results)
            bias_summary = self.factsnap_app.bias_detector.get_bias_summary(all_bias_results)
            fact_summary = self.factsnap_app.fact_verifier.get_verification_summary(all_fact_results) if all_fact_results else {}
        else:
            emotion_summary = {}
            bias_summary = {}
            fact_summary = {}
        
        # Create combined results
        combined_results = {
            'file_info': {
                'file_path': 'Real-time Recording',
                'analysis_type': 'streaming',
                'total_chunks': len(self.analysis_results),
                'total_duration': total_duration,
                'analysis_time': sum(chunk['file_info'].get('analysis_time', 0) for chunk in self.analysis_results),
                'timestamp': datetime.now().isoformat()
            },
            'transcript': {
                'text': combined_transcript.strip(),
                'sentences': all_sentences,
                'sentence_count': len(all_sentences),
                'character_count': len(combined_transcript),
                'word_count': len(combined_transcript.split())
            },
            'emotion_analysis': {
                'results': all_emotion_results,
                'summary': emotion_summary
            },
            'bias_analysis': {
                'results': all_bias_results,
                'summary': bias_summary
            },
            'fact_verification': {
                'results': all_fact_results,
                'summary': fact_summary,
                'claims_extracted': len(all_fact_results)
            },
            'streaming_info': {
                'chunks_processed': len(self.analysis_results),
                'chunk_duration': self.chunk_duration,
                'total_recording_time': total_duration
            }
        }
        
        return combined_results


def test_realtime_audio():
    """
    Test function for real-time audio functionality
    """
    try:
        print("Testing real-time audio recorder...")
        
        # Initialize recorder
        recorder = RealTimeAudioRecorder()
        
        # List available devices
        devices = recorder.list_audio_devices()
        print(f"Available input devices: {len(devices)}")
        for device in devices:
            print(f"  {device['index']}: {device['name']}")
        
        # Test short recording
        print("\nTesting 3-second recording...")
        recorder.start_recording()
        
        # Record for 3 seconds with audio level monitoring
        for i in range(30):  # 3 seconds at 0.1s intervals
            time.sleep(0.1)
            level = recorder.get_audio_level()
            if i % 10 == 0:  # Print every second
                print(f"Audio level: {'█' * int(level * 20)}")
        
        audio_path = recorder.stop_recording()
        
        if audio_path:
            print(f"Test recording saved: {audio_path}")
            print("Real-time audio test completed successfully!")
        else:
            print("Test recording failed!")
        
        recorder.cleanup()
        
    except Exception as e:
        print(f"Error in real-time audio test: {str(e)}")


def test_with_factsnap(duration=5):
    """
    Test real-time analysis with FactSnap-V
    
    Args:
        duration (int): Recording duration in seconds
    """
    try:
        print("Testing real-time analysis with FactSnap-V...")
        
        # Import FactSnap-V
        from main import FactSnapV
        
        # Initialize FactSnap-V
        print("Initializing FactSnap-V...")
        app = FactSnapV()
        
        # Initialize real-time analyzer
        analyzer = RealTimeAnalyzer(app)
        
        # Get available devices
        devices = analyzer.get_available_devices()
        print(f"Available devices: {len(devices)}")
        
        # Record and analyze
        print(f"Recording for {duration} seconds...")
        results = analyzer.record_and_analyze(duration_seconds=duration)
        
        if results:
            print("Analysis completed!")
            print(f"Transcript: {results['transcript']['text'][:100]}...")
            print(f"Emotions detected: {len(results['emotion_analysis']['results'])}")
            print(f"Bias analysis: {len(results['bias_analysis']['results'])}")
            print(f"Facts verified: {len(results['fact_verification']['results'])}")
        
        analyzer.cleanup()
        
    except Exception as e:
        print(f"Error in FactSnap-V test: {str(e)}")


if __name__ == "__main__":
    # Test basic audio recording
    test_realtime_audio()
    
    # Uncomment to test with full FactSnap-V analysis
    # test_with_factsnap(duration=10)
