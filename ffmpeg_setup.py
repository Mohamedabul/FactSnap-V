"""
FFmpeg Setup Utility for FactSnap-V
Helps users install and configure FFmpeg for video processing
"""

import os
import sys
import subprocess
import platform
import urllib.request
import zipfile
import tarfile
import shutil
from pathlib import Path


class FFmpegSetup:
    """
    Handles FFmpeg installation and configuration
    """
    
    def __init__(self):
        self.system = platform.system().lower()
        self.architecture = platform.architecture()[0]
        self.ffmpeg_path = None
        
    def check_ffmpeg(self):
        """
        Check if FFmpeg is already installed and accessible
        """
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=10)
            if result.returncode == 0:
                print("✓ FFmpeg is already installed and accessible")
                self.ffmpeg_path = shutil.which('ffmpeg')
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
            pass
        
        print("✗ FFmpeg not found or not accessible")
        return False
    
    def get_download_url(self):
        """
        Get the appropriate FFmpeg download URL for the current system
        """
        if self.system == "windows":
            if self.architecture == "64bit":
                return "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            else:
                return "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win32-gpl.zip"
        elif self.system == "darwin":  # macOS
            return "https://evermeet.cx/ffmpeg/getrelease/zip"
        elif self.system == "linux":
            return "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"
        else:
            raise Exception(f"Unsupported operating system: {self.system}")
    
    def download_ffmpeg(self, download_dir):
        """
        Download FFmpeg for the current system
        """
        url = self.get_download_url()
        filename = url.split('/')[-1]
        filepath = os.path.join(download_dir, filename)
        
        print(f"Downloading FFmpeg from: {url}")
        print(f"Saving to: {filepath}")
        
        try:
            urllib.request.urlretrieve(url, filepath)
            print("✓ Download completed successfully")
            return filepath
        except Exception as e:
            raise Exception(f"Failed to download FFmpeg: {str(e)}")
    
    def extract_ffmpeg(self, archive_path, extract_dir):
        """
        Extract FFmpeg from the downloaded archive
        """
        print(f"Extracting FFmpeg from: {archive_path}")
        
        try:
            if archive_path.endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
            elif archive_path.endswith('.tar.xz'):
                with tarfile.open(archive_path, 'r:xz') as tar_ref:
                    tar_ref.extractall(extract_dir)
            else:
                raise Exception(f"Unsupported archive format: {archive_path}")
            
            print("✓ Extraction completed successfully")
            
            # Find the ffmpeg executable
            for root, dirs, files in os.walk(extract_dir):
                for file in files:
                    if file.lower() in ['ffmpeg.exe', 'ffmpeg']:
                        ffmpeg_path = os.path.join(root, file)
                        print(f"Found FFmpeg executable: {ffmpeg_path}")
                        return ffmpeg_path
            
            raise Exception("Could not find FFmpeg executable in extracted files")
            
        except Exception as e:
            raise Exception(f"Failed to extract FFmpeg: {str(e)}")
    
    def install_ffmpeg(self, install_dir=None):
        """
        Install FFmpeg on the current system
        """
        if self.check_ffmpeg():
            return True
        
        if install_dir is None:
            if self.system == "windows":
                install_dir = os.path.join(os.environ.get('USERPROFILE', ''), 'ffmpeg')
            else:
                install_dir = os.path.join(os.path.expanduser('~'), 'ffmpeg')
        
        # Create installation directory
        os.makedirs(install_dir, exist_ok=True)
        
        # Create temporary download directory
        download_dir = os.path.join(install_dir, 'download')
        os.makedirs(download_dir, exist_ok=True)
        
        try:
            # Download FFmpeg
            archive_path = self.download_ffmpeg(download_dir)
            
            # Extract FFmpeg
            ffmpeg_path = self.extract_ffmpeg(archive_path, install_dir)
            
            # Move FFmpeg to a convenient location
            if self.system == "windows":
                final_path = os.path.join(install_dir, 'ffmpeg.exe')
            else:
                final_path = os.path.join(install_dir, 'ffmpeg')
            
            if ffmpeg_path != final_path:
                shutil.move(ffmpeg_path, final_path)
            
            # Clean up downloaded files
            shutil.rmtree(download_dir)
            if os.path.exists(archive_path):
                os.remove(archive_path)
            
            print(f"✓ FFmpeg installed successfully to: {final_path}")
            
            # Add to PATH or provide instructions
            self._add_to_path_instructions(final_path)
            
            return True
            
        except Exception as e:
            print(f"✗ FFmpeg installation failed: {str(e)}")
            return False
    
    def _add_to_path_instructions(self, ffmpeg_path):
        """
        Provide instructions for adding FFmpeg to PATH
        """
        print("\n" + "="*60)
        print("FFMPEG INSTALLATION COMPLETED")
        print("="*60)
        print(f"FFmpeg has been installed to: {ffmpeg_path}")
        print("\nTo use FFmpeg with FactSnap-V, you have two options:")
        print("\nOption 1: Add to PATH (Recommended)")
        if self.system == "windows":
            print("1. Open System Properties > Advanced > Environment Variables")
            print("2. Edit the PATH variable")
            print("3. Add this directory: " + os.path.dirname(ffmpeg_path))
            print("4. Restart your terminal/IDE")
        else:
            print("1. Add this line to your ~/.bashrc or ~/.zshrc:")
            print(f"   export PATH=\"{os.path.dirname(ffmpeg_path)}:$PATH\"")
            print("2. Run: source ~/.bashrc")
        
        print("\nOption 2: Set environment variable")
        print(f"Set FFMPEG_BINARY={ffmpeg_path}")
        print("\nAfter completing either option, restart FactSnap-V.")
        print("="*60)
    
    def setup_for_factsnap(self):
        """
        Setup FFmpeg specifically for FactSnap-V
        """
        print("FFmpeg Setup for FactSnap-V")
        print("="*40)
        
        if self.check_ffmpeg():
            print("FFmpeg is already properly configured!")
            return True
        
        print("FFmpeg is required for video processing in FactSnap-V.")
        print("This utility will help you install FFmpeg.")
        
        try:
            # Try to install FFmpeg
            success = self.install_ffmpeg()
            if success:
                print("\n✓ FFmpeg setup completed successfully!")
                print("Please follow the instructions above to complete the setup.")
                return True
            else:
                print("\n✗ FFmpeg setup failed.")
                print("Please install FFmpeg manually or use audio files only.")
                return False
                
        except Exception as e:
            print(f"\n✗ FFmpeg setup failed: {str(e)}")
            print("Please install FFmpeg manually or use audio files only.")
            return False


def main():
    """
    Main function for command-line usage
    """
    setup = FFmpegSetup()
    setup.setup_for_factsnap()


if __name__ == "__main__":
    main()
