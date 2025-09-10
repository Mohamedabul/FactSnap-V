"""
Input module for FactSnap-V
Handles audio and video file processing and audio extraction
"""

import os
import tempfile
import subprocess
import sys
from pathlib import Path
import moviepy.editor as mp
from config import SUPPORTED_AUDIO_FORMATS, SUPPORTED_VIDEO_FORMATS


class InputProcessor:
    """
    Processes input files (audio/video) and extracts audio for speech-to-text
    """
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        self.ffmpeg_available = self._check_ffmpeg()
    
    def _check_ffmpeg(self):
        """
        Check if FFmpeg is available on the system
        """
        try:
            # Try to run ffmpeg -version
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=10)
            if result.returncode == 0:
                print("FFmpeg found on system")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
            pass
        
        # Try to use imageio-ffmpeg as fallback
        try:
            import imageio_ffmpeg
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            if ffmpeg_path and os.path.exists(ffmpeg_path):
                print(f"FFmpeg found via imageio-ffmpeg: {ffmpeg_path}")
                # Set environment variable for MoviePy to use this FFmpeg
                os.environ['FFMPEG_BINARY'] = ffmpeg_path
                return True
        except ImportError:
            pass
        
        print("Warning: FFmpeg not found. Video processing may not work.")
        return False
    
    def is_supported_file(self, file_path):
        """
        Check if the file format is supported
        
        Args:
            file_path (str): Path to the input file
            
        Returns:
            tuple: (is_supported, file_type) where file_type is 'audio' or 'video'
        """
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension in SUPPORTED_AUDIO_FORMATS:
            return True, 'audio'
        elif file_extension in SUPPORTED_VIDEO_FORMATS:
            if not self.ffmpeg_available:
                print("Warning: Video files require FFmpeg. Please install FFmpeg or use audio files only.")
                return False, 'video'
            return True, 'video'
        else:
            return False, None
    
    def extract_audio_from_video(self, video_path, output_path=None):
        """
        Extract audio from video file using MoviePy
        
        Args:
            video_path (str): Path to the video file
            output_path (str): Path for the extracted audio file
            
        Returns:
            str: Path to the extracted audio file
        """
        if not self.ffmpeg_available:
            raise Exception("FFmpeg is required for video processing. Please install FFmpeg or use audio files only.")
        
        try:
            if output_path is None:
                output_path = os.path.join(self.temp_dir, "extracted_audio.wav")
            
            print(f"Extracting audio from video: {video_path}")
            print(f"Output audio path: {output_path}")
            
            # Load video file
            video = mp.VideoFileClip(video_path)
            
            # Extract audio
            audio = video.audio
            
            # Save audio as WAV file
            audio.write_audiofile(output_path, verbose=False, logger=None)
            
            # Clean up
            audio.close()
            video.close()
            
            # Verify the output file was created
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"Audio extraction successful. Output file size: {file_size:,} bytes")
            else:
                raise Exception("Audio extraction failed - output file not created")
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error extracting audio from video: {str(e)}")
    
    def process_input_file(self, file_path):
        """
        Process input file and return path to audio file
        
        Args:
            file_path (str): Path to the input file
            
        Returns:
            str: Path to the audio file ready for speech-to-text
        """
        # Convert to absolute path
        file_path = os.path.abspath(file_path)
        print(f"Processing input file: {file_path}")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Input file not found: {file_path}")
        
        # Check file size
        file_size = os.path.getsize(file_path)
        print(f"Input file size: {file_size:,} bytes")
        
        if file_size == 0:
            raise ValueError("Input file is empty")
        
        is_supported, file_type = self.is_supported_file(file_path)
        
        if not is_supported:
            supported_formats = SUPPORTED_AUDIO_FORMATS + SUPPORTED_VIDEO_FORMATS
            raise ValueError(f"Unsupported file format. Supported formats: {', '.join(supported_formats)}")
        
        try:
            if file_type == 'audio':
                # For audio files, return the path directly
                print(f"Audio file detected: {file_path}")
                return file_path
            elif file_type == 'video':
                # For video files, extract audio
                print(f"Video file detected: {file_path}")
                audio_path = self.extract_audio_from_video(file_path)
                return audio_path
            else:
                raise ValueError(f"Unknown file type: {file_type}")
                
        except Exception as e:
            raise Exception(f"Error processing input file: {str(e)}")
    
    def cleanup(self):
        """
        Clean up temporary files
        """
        try:
            import shutil
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                print(f"Cleaned up temporary directory: {self.temp_dir}")
        except Exception as e:
            print(f"Warning: Could not clean up temporary directory: {str(e)}")


def test_input_processor():
    """
    Test function for the InputProcessor class
    """
    processor = InputProcessor()
    
    # Test supported file detection
    print("Testing file format detection...")
    print(f"test.mp3: {processor.is_supported_file('test.mp3')}")
    print(f"test.mp4: {processor.is_supported_file('test.mp4')}")
    print(f"test.txt: {processor.is_supported_file('test.txt')}")
    
    processor.cleanup()


if __name__ == "__main__":
    test_input_processor()
