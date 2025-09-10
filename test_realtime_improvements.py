"""
Test script for improved real-time audio transcription
Tests the enhanced Whisper model and audio preprocessing
"""

import time
import os
from realtime_audio import RealTimeAudioRecorder
from speech_to_text import SpeechToText


def test_improved_transcription():
    """
    Test the improved real-time audio transcription system
    """
    try:
        print("=" * 60)
        print("🎯 TESTING IMPROVED REAL-TIME AUDIO TRANSCRIPTION")
        print("=" * 60)
        
        # Initialize components
        print("\n🔧 Initializing components...")
        recorder = RealTimeAudioRecorder()
        speech_to_text = SpeechToText()  # Now uses 'medium' model with preprocessing
        
        # List available devices
        devices = recorder.list_audio_devices()
        print(f"\n🎧 Found {len(devices)} audio input devices:")
        for device in devices:
            print(f"   {device['index']}: {device['name']}")
        
        # Test recording parameters
        print(f"\n🎵 Recording Configuration:")
        print(f"   Sample Rate: {recorder.sample_rate:,} Hz (improved from 16kHz)")
        print(f"   Chunk Size: {recorder.chunk_size:,} samples (improved from 1024)")
        print(f"   Audio Format: 16-bit mono")
        print(f"   Whisper Model: {speech_to_text.model_size} (upgraded from 'small')")
        print(f"   Audio Preprocessing: {'Enabled' if speech_to_text.enable_preprocessing else 'Disabled'}")
        
        # Countdown before recording
        print(f"\n🎤 Starting test recording in:")
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("🔴 RECORDING - Please speak clearly in English for 10 seconds!")
        
        # Record for 10 seconds
        recorder.start_recording()
        
        # Show recording progress with audio level
        for i in range(100):  # 10 seconds at 0.1s intervals
            time.sleep(0.1)
            level = recorder.get_audio_level()
            if i % 10 == 0:  # Update every second
                progress = "█" * int(level * 20)
                remaining = 10 - (i // 10)
                print(f"   Recording: {progress:<20} ({remaining}s remaining)")
        
        print("⏹️  Recording stopped, saving audio...")
        audio_path = recorder.stop_recording()
        
        if not audio_path:
            print("❌ Recording failed!")
            return
        
        # Get file info
        file_size = os.path.getsize(audio_path)
        print(f"✅ Recording saved: {os.path.basename(audio_path)}")
        print(f"   File size: {file_size:,} bytes")
        
        # Transcribe with improvements
        print("\n🤖 Transcribing with improved settings...")
        print("   - Using 'medium' Whisper model for better accuracy")
        print("   - Language explicitly set to English")
        print("   - Audio preprocessing enabled")
        print("   - Optimized beam search parameters")
        
        start_time = time.time()
        
        try:
            # Test the enhanced transcription
            result = speech_to_text.transcribe_audio(audio_path)
            transcription_time = time.time() - start_time
            
            print(f"\n✨ TRANSCRIPTION RESULTS:")
            print(f"   Processing Time: {transcription_time:.2f} seconds")
            print(f"   Detected Language: {result['language']}")
            print(f"   Segments: {len(result['segments'])}")
            print(f"\n📝 Transcript:")
            print(f"   \"{result['text']}\"")
            
            # Show segment details if available
            if result['segments']:
                print(f"\n🕐 Segment Breakdown:")
                for i, segment in enumerate(result['segments'][:3]):  # Show first 3 segments
                    start = segment['start']
                    end = segment['end']
                    text = segment['text'].strip()
                    print(f"   [{start:.1f}s - {end:.1f}s]: \"{text}\"")
                
                if len(result['segments']) > 3:
                    print(f"   ... and {len(result['segments']) - 3} more segments")
            
            # Quality assessment
            transcript_length = len(result['text'].strip())
            words = result['text'].split()
            word_count = len(words)
            
            print(f"\n📊 Quality Metrics:")
            print(f"   Characters: {transcript_length}")
            print(f"   Words: {word_count}")
            print(f"   Avg words per second: {word_count / 10:.1f}")
            
            if word_count > 0:
                print("✅ Transcription successful!")
                if word_count >= 10:
                    print("🎉 Good word count - likely captured speech clearly")
                else:
                    print("⚠️  Low word count - check microphone or speak louder")
            else:
                print("⚠️  Empty transcription - no speech detected")
            
        except Exception as e:
            print(f"❌ Transcription failed: {str(e)}")
        
        # Cleanup
        recorder.cleanup()
        
        print("\n" + "=" * 60)
        print("🏁 TEST COMPLETED")
        print("=" * 60)
        
        print("\n💡 IMPROVEMENTS IMPLEMENTED:")
        print("   ✓ Upgraded Whisper model from 'small' to 'medium'")
        print("   ✓ Increased sample rate from 16kHz to 44.1kHz")
        print("   ✓ Larger chunk size for better quality")
        print("   ✓ Explicit English language setting")
        print("   ✓ Audio preprocessing with noise reduction")
        print("   ✓ Optimized Whisper parameters (beam search, temperature)")
        print("   ✓ Better error handling and cleanup")
        
        print("\n📋 NEXT STEPS:")
        print("   • Test with different microphones")
        print("   • Try in various noise environments")
        print("   • Adjust preprocessing parameters if needed")
        print("   • Consider 'large' model for even better accuracy")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_improved_transcription()
