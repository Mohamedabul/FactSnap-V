"""
Command-line interface for FactSnap-V real-time audio analysis
Provides CLI tools for microphone recording and analysis
"""

import sys
import time
import argparse
from datetime import datetime
from main import FactSnapV


def list_audio_devices():
    """
    List all available audio input devices
    """
    try:
        print("🎧 Available Audio Input Devices:")
        print("-" * 50)
        
        app = FactSnapV()
        devices = app.get_available_audio_devices()
        
        if not devices:
            print("❌ No audio input devices found.")
            print("Please check your microphone connection.")
            return
        
        print(f"Found {len(devices)} audio input device(s):\n")
        
        for device in devices:
            print(f"Index: {device['index']}")
            print(f"Name:  {device['name']}")
            print(f"Channels: {device['channels']}")
            print(f"Sample Rate: {device['sample_rate']:.0f} Hz")
            print("-" * 30)
        
        print(f"\nTo use a specific device, use: --device {devices[0]['index']}")
        
    except Exception as e:
        print(f"❌ Error listing devices: {str(e)}")


def record_and_analyze(duration=10, device_index=None, extract_claims=True, output_dir="output"):
    """
    Record audio and perform analysis
    
    Args:
        duration (int): Recording duration in seconds
        device_index (int): Audio device index (None for default)
        extract_claims (bool): Whether to extract and verify facts
        output_dir (str): Output directory for results
    """
    try:
        print("🚀 Starting FactSnap-V Real-time Analysis")
        print("=" * 50)
        print(f"Recording Duration: {duration} seconds")
        print(f"Device Index: {device_index if device_index is not None else 'Default'}")
        print(f"Fact Verification: {'Enabled' if extract_claims else 'Disabled'}")
        print(f"Output Directory: {output_dir}")
        print()
        
        # Initialize FactSnap-V
        print("🔧 Initializing FactSnap-V components...")
        app = FactSnapV()
        print("✅ All components initialized!")
        
        # Show countdown before recording
        print(f"\n🎤 Starting recording in:")
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("🔴 RECORDING STARTED - Please speak now!")
        
        # Perform real-time analysis
        start_time = time.time()
        results = app.analyze_realtime_audio(
            duration_seconds=duration,
            device_index=device_index,
            extract_claims=extract_claims
        )
        
        total_time = time.time() - start_time
        
        if not results:
            print("❌ Analysis failed - no results returned")
            return
        
        print(f"\n✅ Analysis completed in {total_time:.2f} seconds!")
        
        # Display results summary
        print("\n📊 ANALYSIS SUMMARY")
        print("=" * 50)
        
        # Transcript info
        transcript = results['transcript']['text']
        print(f"📝 Transcript ({len(transcript)} characters):")
        print(f"   {transcript[:150]}...")
        print(f"   Sentences: {results['transcript']['sentence_count']}")
        print(f"   Words: {results['transcript']['word_count']}")
        
        # Emotion analysis
        emotion_summary = results['emotion_analysis']['summary']
        if emotion_summary and emotion_summary['emotion_distribution']:
            print(f"\n😊 Emotion Analysis:")
            print(f"   Avg Confidence: {emotion_summary['average_confidence']:.3f}")
            for emotion, data in emotion_summary['emotion_distribution'].items():
                print(f"   {emotion.capitalize()}: {data['count']} ({data['percentage']:.1f}%)")
        
        # Bias analysis
        bias_summary = results['bias_analysis']['summary']
        if bias_summary and bias_summary['bias_distribution']:
            print(f"\n⚖️ Bias Analysis:")
            print(f"   Avg Bias Score: {bias_summary['average_bias_score']:.3f}")
            for level, data in bias_summary['bias_distribution'].items():
                print(f"   {level} Bias: {data['count']} ({data['percentage']:.1f}%)")
        
        # Fact verification
        fact_summary = results['fact_verification']['summary']
        if fact_summary and fact_summary['verification_distribution']:
            print(f"\n🔍 Fact Verification:")
            print(f"   Total Claims: {fact_summary['total_claims']}")
            print(f"   Source Coverage: {fact_summary['source_coverage']:.1f}%")
            for status, data in fact_summary['verification_distribution'].items():
                print(f"   {status}: {data['count']} ({data['percentage']:.1f}%)")
        
        # Export results
        print(f"\n💾 Exporting results to '{output_dir}'...")
        exported_files = app.export_results(results, output_dir, "realtime")
        
        if exported_files:
            print("✅ Results exported successfully:")
            for file_type, file_path in exported_files.items():
                print(f"   {file_type.upper()}: {file_path}")
        
        print("\n🎉 Real-time analysis completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Recording stopped by user")
    except Exception as e:
        print(f"\n❌ Error during real-time analysis: {str(e)}")


def interactive_mode():
    """
    Interactive mode for real-time analysis
    """
    print("🎤 FactSnap-V Interactive Real-time Mode")
    print("=" * 50)
    
    try:
        # Initialize app
        app = FactSnapV()
        print("✅ FactSnap-V initialized!")
        
        # List devices
        devices = app.get_available_audio_devices()
        if devices:
            print(f"\n🎧 Available devices:")
            for i, device in enumerate(devices):
                print(f"   {i}: {device['name']} (Index: {device['index']})")
        
        while True:
            print("\n" + "=" * 30)
            print("Choose an option:")
            print("1. Record and analyze (10 seconds)")
            print("2. Record and analyze (30 seconds)")
            print("3. Record and analyze (custom duration)")
            print("4. List audio devices")
            print("5. Exit")
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == "1":
                record_and_analyze(duration=10, extract_claims=False)
            elif choice == "2":
                record_and_analyze(duration=30, extract_claims=True)
            elif choice == "3":
                try:
                    duration = int(input("Enter duration in seconds (5-300): "))
                    if 5 <= duration <= 300:
                        claims = input("Enable fact verification? (y/n): ").lower() == 'y'
                        record_and_analyze(duration=duration, extract_claims=claims)
                    else:
                        print("Duration must be between 5 and 300 seconds")
                except ValueError:
                    print("Invalid duration entered")
            elif choice == "4":
                list_audio_devices()
            elif choice == "5":
                print("👋 Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1-5.")
                
    except KeyboardInterrupt:
        print("\n\n👋 Exiting interactive mode...")
    except Exception as e:
        print(f"❌ Error in interactive mode: {str(e)}")


def main():
    """
    Main CLI function
    """
    parser = argparse.ArgumentParser(
        description="FactSnap-V Real-time Audio Analysis CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python realtime_cli.py --record 10                 # Record for 10 seconds
  python realtime_cli.py --record 30 --no-facts     # Record 30s without fact checking
  python realtime_cli.py --record 15 --device 1     # Use specific audio device
  python realtime_cli.py --devices                   # List available devices
  python realtime_cli.py --interactive               # Interactive mode
        """
    )
    
    parser.add_argument(
        '--record', '-r',
        type=int,
        metavar='SECONDS',
        help='Record and analyze audio for specified seconds (5-300)'
    )
    
    parser.add_argument(
        '--device', '-d',
        type=int,
        metavar='INDEX',
        help='Audio device index to use (see --devices)'
    )
    
    parser.add_argument(
        '--no-facts', '-nf',
        action='store_true',
        help='Disable fact verification (faster analysis)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='output',
        metavar='DIR',
        help='Output directory for results (default: output)'
    )
    
    parser.add_argument(
        '--devices', '-ls',
        action='store_true',
        help='List available audio input devices'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Start interactive mode'
    )
    
    args = parser.parse_args()
    
    # Handle different modes
    if args.devices:
        list_audio_devices()
    elif args.interactive:
        interactive_mode()
    elif args.record:
        if 5 <= args.record <= 300:
            extract_claims = not args.no_facts
            record_and_analyze(
                duration=args.record,
                device_index=args.device,
                extract_claims=extract_claims,
                output_dir=args.output
            )
        else:
            print("❌ Recording duration must be between 5 and 300 seconds")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
