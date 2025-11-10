#!/usr/bin/env python3
"""
Smart Launcher for Premium Guessing Game
Automatically detects and launches the best available version
"""

import sys
import os
import subprocess
import importlib.util
from pathlib import Path

def check_module_availability(module_name):
    """Check if a module is available"""
    try:
        spec = importlib.util.find_spec(module_name)
        return spec is not None
    except ImportError:
        return False

def check_voice_dependencies():
    """Check if voice control dependencies are available"""
    required_modules = ['pyttsx3', 'speech_recognition', 'pyaudio']
    available_modules = []
    
    for module in required_modules:
        if check_module_availability(module):
            available_modules.append(module)
    
    return len(available_modules) == len(required_modules), available_modules

def test_voice_functionality():
    """Test if voice functionality actually works"""
    try:
        # Try to import voice control
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from voice_control import VoiceController
        
        # Test basic initialization
        vc = VoiceController()
        return vc.is_enabled
        
    except Exception as e:
        print(f"Voice functionality test failed: {e}")
        return False

def get_available_versions():
    """Get list of available game versions"""
    versions = []
    base_path = Path(__file__).parent
    
    # Check for voice-controlled version
    voice_file = base_path / "main_voice_controlled.py"
    if voice_file.exists():
        voice_deps_ok, voice_modules = check_voice_dependencies()
        voice_func_ok = test_voice_functionality() if voice_deps_ok else False
        
        versions.append({
            "name": "Voice-Controlled Premium Edition",
            "file": "main_voice_controlled.py",
            "available": voice_deps_ok and voice_func_ok,
            "features": [
                "🎤 Full voice control",
                "🗣️ Text-to-speech",
                "🎙️ Speech recognition",
                "✨ Advanced animations",
                "🎊 Particle effects",
                "🎮 Multiple input methods"
            ],
            "requirements": voice_modules if not voice_deps_ok else []
        })
    
    # Check for enhanced version
    enhanced_file = base_path / "main_enhanced.py"
    if enhanced_file.exists():
        versions.append({
            "name": "Enhanced Premium Edition",
            "file": "main_enhanced.py",
            "available": True,
            "features": [
                "✨ Advanced animations",
                "🎊 Particle effects",
                "🎮 Premium UI design",
                "📊 Enhanced results"
            ],
            "requirements": []
        })
    
    # Check for basic version
    basic_file = base_path / "main.py"
    if basic_file.exists():
        versions.append({
            "name": "Standard Edition",
            "file": "main.py",
            "available": True,
            "features": [
                "🧪 Periodic Table Mode",
                "🌍 Country Mode",
                "📊 Basic results",
                "🎮 Core gameplay"
            ],
            "requirements": []
        })
    
    return versions

def display_version_info(versions):
    """Display information about available versions"""
    print("🎮 Premium Guessing Game - Smart Launcher")
    print("=" * 60)
    print()
    
    available_versions = [v for v in versions if v["available"]]
    unavailable_versions = [v for v in versions if not v["available"]]
    
    if available_versions:
        print("✅ Available Versions:")
        print()
        for i, version in enumerate(available_versions, 1):
            print(f"{i}. {version['name']}")
            print("   Features:")
            for feature in version['features']:
                print(f"   • {feature}")
            print()
    
    if unavailable_versions:
        print("❌ Unavailable Versions:")
        print()
        for version in unavailable_versions:
            print(f"• {version['name']}")
            if version['requirements']:
                print("  Missing requirements:")
                for req in version['requirements']:
                    print(f"  - {req}")
                print("  Install with: pip install " + " ".join(version['requirements']))
            print()
    
    return available_versions

def select_version(available_versions):
    """Let user select which version to launch"""
    if len(available_versions) == 1:
        print(f"Launching {available_versions[0]['name']}...")
        return available_versions[0]
    
    elif len(available_versions) > 1:
        print("Multiple versions available!")
        print()
        
        while True:
            try:
                choice = input("Select version to launch (1-{}), or 'q' to quit: ".format(len(available_versions)))
                
                if choice.lower() == 'q':
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(available_versions):
                    selected = available_versions[choice_num - 1]
                    print(f"\nLaunching {selected['name']}...")
                    return selected
                else:
                    print("Please enter a valid number.")
                    
            except ValueError:
                print("Please enter a valid number or 'q' to quit.")
    
    else:
        print("❌ No game versions found!")
        print("Please ensure at least one main_*.py file exists.")
        return None

def launch_game(version):
    """Launch the selected game version"""
    if not version:
        return False
    
    try:
        print(f"\nStarting {version['name']}...")
        print("=" * 60)
        
        # Launch the game
        result = subprocess.run([sys.executable, version['file']], cwd=os.path.dirname(os.path.abspath(__file__)))
        
        if result.returncode == 0:
            print(f"\n✅ {version['name']} closed successfully.")
            return True
        else:
            print(f"\n❌ {version['name']} exited with error code {result.returncode}")
            return False
            
    except KeyboardInterrupt:
        print(f"\n🛑 {version['name']} interrupted by user.")
        return True
    except Exception as e:
        print(f"\n❌ Error launching {version['name']}: {e}")
        return False

def main():
    """Main launcher function"""
    # Get available versions
    versions = get_available_versions()
    
    if not versions:
        print("❌ No game versions found!")
        print("Please ensure you have at least one main_*.py file.")
        return
    
    # Display version information
    available_versions = display_version_info(versions)
    
    if not available_versions:
        print("❌ No playable versions available!")
        print("Please install missing dependencies and try again.")
        return
    
    # Let user select version
    selected_version = select_version(available_versions)
    
    if selected_version:
        # Launch the game
        launch_game(selected_version)
    else:
        print("\nGame launch cancelled.")

if __name__ == "__main__":
    main()