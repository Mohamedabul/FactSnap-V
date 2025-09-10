"""
Test script for FactSnap-V real-time functionality
Tests microphone recording and real-time analysis pipeline
"""

import os
import sys
import time
from datetime import datetime


def test_audio_dependencies():
    """
    Test if all required audio dependencies are installed
    """
    print("=" * 60)
    print("TESTING AUDIO DEPENDENCIES")
    print("=" * 60)
    
    dependencies = [
        'pyaudio',
        'numpy', 
        'wave',
        'tempfile'
    ]
    
    failed_imports = []
    
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"✓ {dep}")
        except ImportError as e:
            print(f"✗ {dep} - {str(e)}")
            failed_imports.append(dep)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Install missing dependencies with: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All audio dependencies are available!")
        return True


def test_microphone_access():
    """
    Test microphone access and basic recording
    """
    print("\n" + "=" * 60)
    print("TESTING MICROPHONE ACCESS")
    print("=" * 60)
    
    try:
        from realtime_audio import RealTimeAudioRecorder
        
        # Initialize recorder
        print("Initializing audio recorder...")
        recorder = RealTimeAudioRecorder()
        
        # List available devices
        devices = recorder.list_audio_devices()
        print(f"Found {len(devices)} audio input devices:")
        
        for device in devices:
            print(f"  {device['index']}: {device['name']} ({device['channels']} channels)")
        
        if not devices:
            print("❌ No audio input devices found!")
            return False
        
        # Test basic recording
        print(f"\nTesting 3-second recording with default device...")
        recorder.start_recording()
        
        # Monitor audio levels
        for i in range(30):  # 3 seconds at 0.1s intervals
            time.sleep(0.1)
            level = recorder.get_audio_level()
            if i % 10 == 0:  # Print every second
                level_bar = "█" * int(level * 20)
                print(f"Audio level: [{level_bar:<20}] {level:.3f}")
        
        # Stop recording
        audio_path = recorder.stop_recording()
        recorder.cleanup()
        
        if audio_path and os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            print(f"✅ Recording successful!")
            print(f"   File: {audio_path}")
            print(f"   Size: {file_size:,} bytes")
            
            # Clean up test file
            try:
                os.remove(audio_path)
            except:
                pass
            
            return True
        else:
            print("❌ Recording failed - no output file created")
            return False
            
    except Exception as e:
        print(f"❌ Microphone test failed: {str(e)}")
        return False


def test_realtime_analyzer():
    """
    Test real-time analyzer without FactSnap-V integration
    """
    print("\n" + "=" * 60)
    print("TESTING REAL-TIME ANALYZER")
    print("=" * 60)
    
    try:
        from realtime_audio import RealTimeAnalyzer
        
        # Test analyzer initialization
        print("Initializing real-time analyzer...")
        analyzer = RealTimeAnalyzer()
        
        # Test device listing
        devices = analyzer.get_available_devices()
        print(f"Analyzer found {len(devices)} devices")
        
        analyzer.cleanup()
        print("✅ Real-time analyzer test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Real-time analyzer test failed: {str(e)}")
        return False


def test_full_pipeline():
    """
    Test complete real-time analysis pipeline with FactSnap-V
    """
    print("\n" + "=" * 60)
    print("TESTING FULL REAL-TIME PIPELINE")
    print("=" * 60)
    
    try:
        # Import and initialize FactSnap-V
        print("Initializing FactSnap-V...")
        from main import FactSnapV
        
        app = FactSnapV()
        print("✅ FactSnap-V initialized successfully!")
        
        # Test device access
        print("\nTesting audio device access...")
        devices = app.get_available_audio_devices()
        print(f"Found {len(devices)} audio devices via FactSnap-V")
        
        # Test short real-time analysis
        print("\nTesting 5-second real-time analysis...")
        print("Please speak into your microphone for 5 seconds...")
        
        start_time = time.time()
        results = app.analyze_realtime_audio(
            duration_seconds=5,
            device_index=None,  # Use default device
            extract_claims=False  # Skip fact verification for speed
        )
        
        if results:
            print(f"✅ Real-time analysis completed in {time.time() - start_time:.2f} seconds!")
            
            # Print summary
            transcript = results['transcript']['text']
            print(f"\nTranscript: {transcript[:100]}...")
            print(f"Sentences: {results['transcript']['sentence_count']}")
            print(f"Emotions analyzed: {len(results['emotion_analysis']['results'])}")
            print(f"Bias analyzed: {len(results['bias_analysis']['results'])}")
            
            # Print emotion summary if available
            emotion_summary = results['emotion_analysis']['summary']
            if emotion_summary and emotion_summary['emotion_distribution']:
                print("\nEmotion Distribution:")
                for emotion, data in emotion_summary['emotion_distribution'].items():
                    print(f"  {emotion.capitalize()}: {data['count']} ({data['percentage']:.1f}%)")
            
            # Print bias summary if available
            bias_summary = results['bias_analysis']['summary']
            if bias_summary and bias_summary['bias_distribution']:
                print("\nBias Distribution:")
                for level, data in bias_summary['bias_distribution'].items():
                    print(f"  {level}: {data['count']} ({data['percentage']:.1f}%)")
            
            return True
        else:
            print("❌ Real-time analysis failed - no results returned")
            return False
            
    except Exception as e:
        print(f"❌ Full pipeline test failed: {str(e)}")
        return False


def test_streaming_analyzer():
    """
    Test streaming analyzer for continuous analysis
    """
    print("\n" + "=" * 60)
    print("TESTING STREAMING ANALYZER")
    print("=" * 60)
    
    try:
        from main import FactSnapV
        from realtime_audio import StreamingAnalyzer
        
        # Initialize FactSnap-V
        print("Initializing FactSnap-V for streaming...")
        app = FactSnapV()
        
        # Initialize streaming analyzer
        print("Initializing streaming analyzer...")
        streaming_analyzer = StreamingAnalyzer(app, chunk_duration=3.0)
        
        print("✅ Streaming analyzer initialized!")
        print("Note: Full streaming test requires manual interaction")
        print("      Run the Streamlit app to test streaming functionality")
        
        # Cleanup
        streaming_analyzer.stop_streaming_analysis()
        
        return True
        
    except Exception as e:
        print(f"❌ Streaming analyzer test failed: {str(e)}")
        return False


def main():
    """
    Main test function
    """
    print("FactSnap-V Real-time Audio Testing Suite")
    print("=" * 60)
    print(f"Test started at: {datetime.now()}")
    print(f"Platform: {sys.platform}")
    print(f"Python version: {sys.version}")
    
    # Run all tests
    tests = [
        ("Audio Dependencies", test_audio_dependencies),
        ("Microphone Access", test_microphone_access),
        ("Real-time Analyzer", test_realtime_analyzer),
        ("Streaming Analyzer", test_streaming_analyzer),
        ("Full Pipeline", test_full_pipeline)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running test: {test_name}")
        try:
            if test_func():
                passed_tests += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {str(e)}")
    
    # Final summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests passed: {passed_tests}/{total_tests}")
    print(f"Success rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! Real-time functionality is ready to use.")
        print("\nTo use real-time features:")
        print("1. Run: streamlit run app.py")
        print("2. Select 'Record Live Audio' option")
        print("3. Choose your microphone and record duration")
        print("4. Click 'Start Recording' to begin analysis")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("\nCommon issues and solutions:")
        print("1. PyAudio not installed: pip install pyaudio")
        print("2. No microphone detected: Check microphone connection")
        print("3. Permission issues: Allow microphone access for Python/terminal")
        print("4. Audio driver issues: Update audio drivers")
    
    print(f"\nTest completed at: {datetime.now()}")


def test_specific_device():
    """
    Test with a specific audio device
    """
    print("\n" + "=" * 60)
    print("DEVICE-SPECIFIC TESTING")
    print("=" * 60)
    
    try:
        from realtime_audio import RealTimeAudioRecorder
        
        recorder = RealTimeAudioRecorder()
        devices = recorder.list_audio_devices()
        
        if not devices:
            print("No devices available for testing")
            return
        
        print("Available devices:")
        for i, device in enumerate(devices):
            print(f"{i}: {device['name']} (Index: {device['index']})")
        
        # Test first available device
        test_device = devices[0]
        print(f"\nTesting device: {test_device['name']}")
        
        recorder.start_recording(test_device['index'])
        print("Recording for 2 seconds...")
        time.sleep(2)
        
        audio_path = recorder.stop_recording()
        recorder.cleanup()
        
        if audio_path:
            print(f"✅ Device test successful: {audio_path}")
            try:
                os.remove(audio_path)
            except:
                pass
        else:
            print("❌ Device test failed")
            
    except Exception as e:
        print(f"❌ Device test error: {str(e)}")


if __name__ == "__main__":
    # Run main test suite
    main()
    
    # Optional: Run device-specific test
    # Uncomment the line below to test specific devices
    # test_specific_device()
