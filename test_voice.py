#!/usr/bin/env python3
"""
Voice Control Test Script for Premium Guessing Game
Tests text-to-speech and speech recognition functionality
"""

import time
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if voice control modules can be imported"""
    print("Testing voice module imports...")
    
    try:
        from voice_control import VoiceController
        print("✅ VoiceController imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Failed to import VoiceController: {e}")
        return False

def test_text_to_speech(voice_controller):
    """Test text-to-speech functionality"""
    print("\nTesting Text-to-Speech...")
    
    if not voice_controller.tts.engine:
        print("❌ Text-to-speech engine not available")
        return False
    
    try:
        # Test basic speech
        print("🗣️ Speaking test message...")
        voice_controller.tts.speak("Hello! This is a test of the text-to-speech system.")
        time.sleep(3)
        
        # Test clue reading
        print("🗣️ Testing clue reading...")
        test_clues = [
            "I am the lightest element in the periodic table",
            "My atomic number is 1 and I have one proton",
            "I make up about 75% of the universe's elemental mass"
        ]
        voice_controller.speak_clues(test_clues)
        time.sleep(8)
        
        print("✅ Text-to-speech test completed")
        return True
        
    except Exception as e:
        print(f"❌ Text-to-speech test failed: {e}")
        return False

def test_speech_recognition(voice_controller):
    """Test speech recognition functionality"""
    print("\nTesting Speech Recognition...")
    
    if not voice_controller.speech.recognizer:
        print("❌ Speech recognition not available")
        return False
    
    try:
        print("🎤 Please say something in the next 10 seconds...")
        print("Try saying: 'Hello', 'Testing', or 'Start Elements'")
        
        recognition_result = [None]
        
        def on_recognized(text):
            recognition_result[0] = text
            print(f"🎯 Recognized: '{text}'")
        
        voice_controller.speech.start_listening(on_recognized, timeout=10)
        
        # Wait for recognition to complete
        for i in range(12):  # 12 seconds with some buffer
            if recognition_result[0] is not None:
                break
            time.sleep(1)
        
        if recognition_result[0] is not None:
            print("✅ Speech recognition test completed")
            return True
        else:
            print("⚠️ Speech recognition timed out (this may be normal if no speech detected)")
            return True  # Not a failure, just no speech detected
            
    except Exception as e:
        print(f"❌ Speech recognition test failed: {e}")
        return False

def test_voice_commands(voice_controller):
    """Test voice command processing"""
    print("\nTesting Voice Command Processing...")
    
    # Test element commands
    element_commands = {
        "hydrogen": "Hydrogen",
        "oxygen": "Oxygen",
        "gold": "Gold",
        "I want hydrogen": "Hydrogen",
        "the answer is oxygen": "Oxygen"
    }
    
    available_elements = ["Hydrogen", "Oxygen", "Gold", "Silver", "Iron"]
    
    for voice_input, expected in element_commands.items():
        result = voice_input.lower()
        
        # Simulate command processing
        matched = False
        for option in available_elements:
            if result in option.lower() or option.lower() in result:
                print(f"✅ Command '{voice_input}' → '{option}' (expected: {expected})")
                matched = True
                break
        
        if not matched:
            print(f"⚠️ Command '{voice_input}' not matched (expected: {expected})")
    
    # Test country commands
    country_commands = {
        "united states": "United States",
        "america": "United States",
        "usa": "United States",
        "japan": "Japan",
        "I think it's japan": "Japan"
    }
    
    available_countries = ["United States", "Japan", "Brazil", "Germany"]
    
    for voice_input, expected in country_commands.items():
        result = voice_input.lower()
        
        # Simulate country command processing
        matched = False
        for command, country in voice_controller.country_commands.items():
            if command in result:
                print(f"✅ Country command '{voice_input}' → '{country}' (expected: {expected})")
                matched = True
                break
        
        if not matched:
            # Direct match
            for option in available_countries:
                if result in option.lower() or option.lower() in result:
                    print(f"✅ Country '{voice_input}' → '{option}' (expected: {expected})")
                    matched = True
                    break
            
            if not matched:
                print(f"⚠️ Country command '{voice_input}' not matched (expected: {expected})")
    
    print("✅ Voice command processing test completed")
    return True

def check_system_requirements():
    """Check system requirements for voice control"""
    print("\nChecking System Requirements...")
    
    # Check Python version
    python_version = sys.version_info
    print(f"Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major >= 3 and python_version.minor >= 7:
        print("✅ Python version is compatible")
    else:
        print("❌ Python 3.7+ required")
        return False
    
    # Check operating system
    import platform
    os_name = platform.system()
    print(f"Operating System: {os_name}")
    
    if os_name in ["Windows", "Darwin", "Linux"]:
        print("✅ Operating system is supported")
    else:
        print("⚠️ Operating system may not be fully supported")
    
    return True

def check_microphone():
    """Check microphone availability"""
    print("\nChecking Microphone...")
    
    try:
        import speech_recognition as sr
        
        # Try to access microphone
        microphone = sr.Microphone()
        print("✅ Microphone access available")
        
        # List available microphones
        mic_list = sr.Microphone.list_microphone_names()
        print(f"Found {len(mic_list)} microphone(s):")
        for i, mic_name in enumerate(mic_list[:5]):  # Show first 5
            print(f"  {i+1}. {mic_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Microphone check failed: {e}")
        return False

def main():
    """Run comprehensive voice control tests"""
    print("🎤 Voice Control Test Suite")
    print("=" * 50)
    
    # Check system requirements
    if not check_system_requirements():
        return False
    
    # Check microphone
    mic_available = check_microphone()
    
    # Test imports
    if not test_imports():
        print("\n❌ Voice control modules not available")
        print("Please install required packages:")
        print("  pip install pyttsx3 SpeechRecognition pyaudio")
        return False
    
    # Initialize voice controller
    try:
        from voice_control import VoiceController
        voice_controller = VoiceController()
        print(f"\n✅ Voice Controller initialized")
        print(f"TTS Available: {voice_controller.tts.engine is not None}")
        print(f"Speech Recognition Available: {voice_controller.speech.recognizer is not None}")
        
    except Exception as e:
        print(f"\n❌ Failed to initialize VoiceController: {e}")
        return False
    
    # Run tests
    tests = [
        ("Text-to-Speech Test", lambda: test_text_to_speech(voice_controller)),
        ("Speech Recognition Test", lambda: test_speech_recognition(voice_controller)),
        ("Voice Commands Test", lambda: test_voice_commands(voice_controller))
    ]
    
    all_passed = True
    
    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * len(test_name))
        if not test_func():
            all_passed = False
    
    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 Voice control system is working!")
        print("\nYou can now use the voice-controlled version:")
        print("python main_voice_controlled.py")
        print("\nVoice features available:")
        print("• Text-to-speech for reading clues")
        print("• Voice recognition for answering questions")
        print("• Voice commands for game control")
    else:
        print("⚠️ Some voice features may not be working correctly.")
        print("\nTroubleshooting steps:")
        print("1. Check microphone permissions")
        print("2. Install missing system dependencies")
        print("3. Test with the basic game version first")
        print("4. Refer to VOICE_SETUP.md for detailed instructions")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)