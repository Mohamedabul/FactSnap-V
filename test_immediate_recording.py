"""
Test script to verify immediate recording functionality
"""

import time
from datetime import datetime
from realtime_audio import RealTimeAudioRecorder


def test_immediate_recording():
    """
    Test that recording starts immediately when requested
    """
    print("🧪 Testing Immediate Recording Functionality")
    print("=" * 50)
    
    try:
        # Initialize recorder
        print("Initializing audio recorder...")
        recorder = RealTimeAudioRecorder()
        
        # List available devices
        devices = recorder.list_audio_devices()
        print(f"Available input devices: {len(devices)}")
        for device in devices:
            print(f"  {device['index']}: {device['name']}")
        
        print(f"\nTesting immediate recording start...")
        
        # Record timestamp when we start recording
        start_time = time.time()
        print(f"🎤 Start recording command issued at: {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
        
        # Start recording (should be immediate)
        recorder.start_recording()
        actual_start_time = time.time()
        
        # Calculate delay
        start_delay = actual_start_time - start_time
        print(f"🎤 Recording actually started at: {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
        print(f"⏱️ Start delay: {start_delay*1000:.1f} milliseconds")
        
        if start_delay < 0.1:  # Less than 100ms is considered immediate
            print("✅ PASS: Recording started immediately!")
        else:
            print("❌ FAIL: Recording had significant delay")
        
        # Monitor audio levels for 3 seconds to confirm recording is active
        print(f"\n🎧 Monitoring audio levels for 3 seconds...")
        for i in range(30):  # 3 seconds at 0.1s intervals
            level = recorder.get_audio_level()
            if level > 0:
                level_bar = "█" * int(level * 20)
                print(f"Audio Level: {level_bar} ({level:.3f})")
            else:
                print("Audio Level: ⬜ (0.000) - Silence or no input")
            time.sleep(0.1)
        
        # Stop recording
        print(f"\n⏹️ Stopping recording...")
        stop_time = time.time()
        audio_path = recorder.stop_recording()
        actual_stop_time = time.time()
        
        stop_delay = actual_stop_time - stop_time
        print(f"⏱️ Stop delay: {stop_delay*1000:.1f} milliseconds")
        
        # Verify recording was saved
        if audio_path:
            import os
            file_size = os.path.getsize(audio_path)
            print(f"✅ Recording saved: {audio_path}")
            print(f"📄 File size: {file_size:,} bytes")
            
            # Calculate actual recording duration
            actual_duration = actual_stop_time - actual_start_time
            print(f"⏱️ Actual recording duration: {actual_duration:.2f} seconds")
        else:
            print("❌ FAIL: No recording file was created")
        
        # Cleanup
        recorder.cleanup()
        print(f"\n🧹 Cleanup completed")
        
        print(f"\n🎯 TEST SUMMARY:")
        print(f"   Start delay: {start_delay*1000:.1f}ms {'✅' if start_delay < 0.1 else '❌'}")
        print(f"   Stop delay: {stop_delay*1000:.1f}ms {'✅' if stop_delay < 0.1 else '❌'}")
        print(f"   Recording saved: {'✅' if audio_path else '❌'}")
        
        return start_delay < 0.1 and stop_delay < 0.1 and audio_path is not None
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False


def test_progress_callback():
    """
    Test the progress callback functionality
    """
    print("\n🧪 Testing Progress Callback Functionality")
    print("=" * 50)
    
    progress_updates = []
    
    def progress_callback(progress):
        """Test progress callback function"""
        progress_updates.append({
            'progress': progress,
            'timestamp': time.time()
        })
        print(f"📊 Progress: {progress*100:.1f}%")
    
    try:
        # Import main app
        from main import FactSnapV
        
        print("Initializing FactSnap-V for progress test...")
        app = FactSnapV()
        
        print("Starting 5-second recording with progress updates...")
        start_time = time.time()
        
        results = app.analyze_realtime_audio_with_progress(
            duration_seconds=5,
            device_index=None,
            extract_claims=False,  # Disable for faster testing
            progress_callback=progress_callback
        )
        
        total_time = time.time() - start_time
        
        print(f"\n📊 Progress Test Results:")
        print(f"   Total updates: {len(progress_updates)}")
        print(f"   Total time: {total_time:.2f} seconds")
        print(f"   Recording successful: {'✅' if results else '❌'}")
        
        if progress_updates:
            first_update = progress_updates[0]['progress']
            last_update = progress_updates[-1]['progress']
            print(f"   First progress: {first_update*100:.1f}%")
            print(f"   Last progress: {last_update*100:.1f}%")
            print(f"   Progress range: {'✅' if first_update < last_update and last_update >= 0.95 else '❌'}")
        
        return len(progress_updates) > 0 and results is not None
        
    except Exception as e:
        print(f"❌ ERROR in progress test: {str(e)}")
        return False


if __name__ == "__main__":
    print("🚀 FactSnap-V Immediate Recording Test Suite")
    print("=" * 60)
    
    # Test 1: Immediate recording
    test1_passed = test_immediate_recording()
    
    # Test 2: Progress callback
    test2_passed = test_progress_callback()
    
    # Overall results
    print(f"\n🏁 FINAL RESULTS")
    print("=" * 30)
    print(f"Immediate Recording Test: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Progress Callback Test: {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    print(f"Overall: {'🎉 ALL TESTS PASSED' if test1_passed and test2_passed else '⚠️ SOME TESTS FAILED'}")
