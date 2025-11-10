#!/usr/bin/env python3
"""
Test script to verify the guessing game functionality
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import customtkinter
        print("✅ CustomTkinter imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import CustomTkinter: {e}")
        return False
    
    try:
        import json
        print("✅ JSON module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import JSON: {e}")
        return False
    
    try:
        import random
        print("✅ Random module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Random: {e}")
        return False
    
    return True

def test_data_files():
    """Test if data files exist and are valid"""
    print("\nTesting data files...")
    
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    
    # Test elements data
    elements_file = os.path.join(data_dir, 'elements_data.json')
    if os.path.exists(elements_file):
        try:
            with open(elements_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                elements = data.get('elements', [])
                print(f"✅ Elements data loaded: {len(elements)} elements")
                
                # Test element structure
                if elements:
                    element = elements[0]
                    required_keys = ['name', 'symbol', 'atomic_number', 'clues']
                    for key in required_keys:
                        if key not in element:
                            print(f"❌ Missing key '{key}' in element data")
                            return False
                    print("✅ Element data structure is correct")
                
        except Exception as e:
            print(f"❌ Failed to load elements data: {e}")
            return False
    else:
        print(f"❌ Elements data file not found: {elements_file}")
        return False
    
    # Test countries data
    countries_file = os.path.join(data_dir, 'countries_data.json')
    if os.path.exists(countries_file):
        try:
            with open(countries_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                countries = data.get('countries', [])
                print(f"✅ Countries data loaded: {len(countries)} countries")
                
                # Test country structure
                if countries:
                    country = countries[0]
                    required_keys = ['name', 'capital', 'continent', 'clues']
                    for key in required_keys:
                        if key not in country:
                            print(f"❌ Missing key '{key}' in country data")
                            return False
                    print("✅ Country data structure is correct")
                
        except Exception as e:
            print(f"❌ Failed to load countries data: {e}")
            return False
    else:
        print(f"❌ Countries data file not found: {countries_file}")
        return False
    
    return True

def test_main_class():
    """Test if the main game class can be instantiated"""
    print("\nTesting main game class...")
    try:
        from main import GuessingGame
        print("✅ GuessingGame class imported successfully")
        
        # We can't actually create the GUI in a test environment
        # but we can test the class structure
        game_class = GuessingGame
        required_methods = [
            '__init__', 'load_game_data', 'show_title_screen',
            'show_elements_question', 'show_countries_question',
            'show_results', 'run'
        ]
        
        for method in required_methods:
            if hasattr(game_class, method):
                print(f"✅ Method '{method}' exists")
            else:
                print(f"❌ Method '{method}' missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to import GuessingGame class: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Premium Guessing Game - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Data Files Test", test_data_files),
        ("Main Class Test", test_main_class)
    ]
    
    all_passed = True
    
    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * len(test_name))
        if not test_func():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! The game should work correctly.")
        print("\nTo run the game:")
        print("- Windows: double-click run_game.bat")
        print("- Linux/Mac: run './run_game.sh' in terminal")
        print("- Or: python main.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Install required packages: pip install -r requirements.txt")
        print("2. Ensure data files exist in the 'data/' directory")
        print("3. Check that Python 3.7+ is installed")
    
    return all_passed

if __name__ == "__main__":
    main()