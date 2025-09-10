"""
Test script to verify FFmpeg functionality for FactSnap-V
"""

import os
import sys
import subprocess
from input_processor import InputProcessor


def test_ffmpeg_detection():
    """
    Test FFmpeg detection in InputProcessor
    """
    print("Testing FFmpeg detection...")
    print("="*40)
    
    try:
        processor = InputProcessor()
        
        if processor.ffmpeg_available:
            print("✓ FFmpeg is available and working!")
            return True
        else:
            print("✗ FFmpeg is not available")
            print("\nTo fix this issue:")
            print("1. Run: python ffmpeg_setup.py")
            print("2. Or install FFmpeg manually")
            print("3. Or use audio files only (no video processing)")
            return False
            
    except Exception as e:
        print(f"✗ Error testing FFmpeg: {str(e)}")
        return False


def test_system_ffmpeg():
    """
    Test if FFmpeg is available system-wide
    """
    print("\nTesting system FFmpeg...")
    print("="*40)
    
    try:
        # Try to run ffmpeg -version
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=10)
        
        if result.returncode == 0:
            print("✓ System FFmpeg found and working!")
            # Print first line of version info
            version_line = result.stdout.split('\n')[0]
            print(f"  Version: {version_line}")
            return True
        else:
            print("✗ System FFmpeg returned error")
            return False
            
    except FileNotFoundError:
        print("✗ FFmpeg not found in system PATH")
        return False
    except subprocess.TimeoutExpired:
        print("✗ FFmpeg command timed out")
        return False
    except Exception as e:
        print(f"✗ Error testing system FFmpeg: {str(e)}")
        return False


def test_imageio_ffmpeg():
    """
    Test imageio-ffmpeg fallback
    """
    print("\nTesting imageio-ffmpeg fallback...")
    print("="*40)
    
    try:
        import imageio_ffmpeg
        
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        if ffmpeg_path and os.path.exists(ffmpeg_path):
            print("✓ imageio-ffmpeg found FFmpeg!")
            print(f"  Path: {ffmpeg_path}")
            
            # Test if this FFmpeg works
            try:
                result = subprocess.run([ffmpeg_path, '-version'], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=10)
                if result.returncode == 0:
                    print("  ✓ This FFmpeg executable is working!")
                    return True
                else:
                    print("  ✗ This FFmpeg executable has issues")
                    return False
            except Exception as e:
                print(f"  ✗ Error testing imageio-ffmpeg FFmpeg: {str(e)}")
                return False
        else:
            print("✗ imageio-ffmpeg could not find FFmpeg")
            return False
            
    except ImportError:
        print("✗ imageio-ffmpeg not installed")
        return False
    except Exception as e:
        print(f"✗ Error testing imageio-ffmpeg: {str(e)}")
        return False


def main():
    """
    Run all FFmpeg tests
    """
    print("FactSnap-V FFmpeg Test Suite")
    print("="*50)
    
    # Test system FFmpeg
    system_ffmpeg = test_system_ffmpeg()
    
    # Test imageio-ffmpeg fallback
    imageio_ffmpeg = test_imageio_ffmpeg()
    
    # Test InputProcessor FFmpeg detection
    processor_ffmpeg = test_ffmpeg_detection()
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    if system_ffmpeg or imageio_ffmpeg:
        print("✓ FFmpeg is available and should work with FactSnap-V!")
        if system_ffmpeg:
            print("  - System FFmpeg: Working")
        if imageio_ffmpeg:
            print("  - imageio-ffmpeg: Working")
    else:
        print("✗ FFmpeg is not available")
        print("\nSOLUTIONS:")
        print("1. Run: python ffmpeg_setup.py")
        print("2. Install FFmpeg manually and add to PATH")
        print("3. Use audio files only (no video processing)")
    
    print("\nNote: Audio files work without FFmpeg.")
    print("Video files require FFmpeg for audio extraction.")


if __name__ == "__main__":
    main()

