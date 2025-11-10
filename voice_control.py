"""
Voice Control Module for Premium Guessing Game
Provides text-to-speech and speech recognition functionality
"""

import threading
import time
import queue
from typing import Optional, Callable, List
import re

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("Warning: pyttsx3 not available. Text-to-speech disabled.")

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False
    print("Warning: speech_recognition not available. Voice input disabled.")

class TextToSpeech:
    """Text-to-speech engine wrapper"""
    def __init__(self):
        self.engine = None
        self.is_speaking = False
        self.speech_queue = queue.Queue()
        self.speaking_thread = None
        
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)  # Speed of speech
                self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
                
                # Try to set a female voice
                voices = self.engine.getProperty('voices')
                if voices:
                    # Try to find a female voice, otherwise use the first available
                    female_voice = None
                    for voice in voices:
                        if 'female' in voice.name.lower() or 'woman' in voice.name.lower():
                            female_voice = voice.id
                            break
                    
                    if female_voice:
                        self.engine.setProperty('voice', female_voice)
                    else:
                        self.engine.setProperty('voice', voices[0].id)
                        
            except Exception as e:
                print(f"Failed to initialize TTS engine: {e}")
                self.engine = None
                TTS_AVAILABLE = False
    
    def speak(self, text: str, callback: Optional[Callable] = None):
        """Speak the given text"""
        if not TTS_AVAILABLE or not self.engine:
            if callback:
                callback()
            return
        
        # Add to speech queue
        self.speech_queue.put((text, callback))
        
        # Start speaking thread if not already running
        if not self.speaking_thread or not self.speaking_thread.is_alive():
            self.speaking_thread = threading.Thread(target=self._process_speech_queue)
            self.speaking_thread.daemon = True
            self.speaking_thread.start()
    
    def _process_speech_queue(self):
        """Process speech queue in background thread"""
        while True:
            try:
                text, callback = self.speech_queue.get(timeout=0.1)
                self.is_speaking = True
                
                # Clean up text for better speech
                clean_text = self._clean_text_for_speech(text)
                
                # Speak the text
                self.engine.say(clean_text)
                self.engine.runAndWait()
                
                self.is_speaking = False
                
                # Call callback if provided
                if callback:
                    callback()
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Speech error: {e}")
                self.is_speaking = False
                if callback:
                    callback()
    
    def _clean_text_for_speech(self, text: str) -> str:
        """Clean text for better speech synthesis"""
        # Remove emojis and special characters
        text = re.sub(r'[^\w\s.,!?;:()\-]', ' ', text)
        
        # Replace common abbreviations
        replacements = {
            "e.g.": "for example",
            "i.e.": "that is",
            "etc.": "et cetera",
            "vs.": "versus",
            "Dr.": "Doctor",
            "Mr.": "Mister",
            "Mrs.": "Misses",
            "Ms.": "Miss",
            "USA": "United States of America",
            "UK": "United Kingdom",
        }
        
        for abbrev, full in replacements.items():
            text = text.replace(abbrev, full)
        
        # Handle chemical symbols (e.g., "H2O" -> "H 2 O")
        text = re.sub(r'([A-Z][a-z]?)(\d+)', r'\1 \2 ', text)
        
        # Handle atomic numbers
        text = re.sub(r'atomic number (\d+)', r'atomic number \1', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def stop(self):
        """Stop current speech"""
        if self.engine:
            self.engine.stop()
        self.is_speaking = False
    
    def is_busy(self) -> bool:
        """Check if currently speaking"""
        return self.is_speaking

class SpeechRecognition:
    """Speech recognition engine wrapper"""
    def __init__(self):
        self.recognizer = None
        self.microphone = None
        self.is_listening = False
        self.listen_thread = None
        self.callback = None
        
        if SR_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                
                # Calibrate microphone for ambient noise
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                # Set recognition parameters
                self.recognizer.energy_threshold = 300  # Minimum audio energy to consider for recording
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = 0.8  # Seconds of non-speaking audio before a phrase is considered complete
                
            except Exception as e:
                print(f"Failed to initialize speech recognition: {e}")
                self.recognizer = None
                self.microphone = None
                SR_AVAILABLE = False
    
    def start_listening(self, callback: Callable[[str], None], timeout: int = 10):
        """Start listening for speech"""
        if not SR_AVAILABLE or not self.recognizer or not self.microphone:
            callback("")  # Return empty string if speech recognition unavailable
            return
        
        self.callback = callback
        self.is_listening = True
        
        # Start listening in background thread
        self.listen_thread = threading.Thread(target=self._listen_for_speech, args=(timeout,))
        self.listen_thread.daemon = True
        self.listen_thread.start()
    
    def _listen_for_speech(self, timeout: int):
        """Listen for speech in background thread"""
        try:
            with self.microphone as source:
                print("Listening for speech...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                
                print("Processing speech...")
                
                # Try Google Speech Recognition first
                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"Google Recognition: {text}")
                    self._process_result(text)
                    return
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    print(f"Google Recognition error: {e}")
                
                # Fallback to Sphinx if available
                try:
                    text = self.recognizer.recognize_sphinx(audio)
                    print(f"Sphinx Recognition: {text}")
                    self._process_result(text)
                    return
                except sr.UnknownValueError:
                    pass
                except Exception as e:
                    print(f"Sphinx Recognition error: {e}")
                
                # If both fail, return empty string
                print("Could not understand audio")
                self._process_result("")
                
        except sr.WaitTimeoutError:
            print("Listening timed out")
            self._process_result("")
        except Exception as e:
            print(f"Speech recognition error: {e}")
            self._process_result("")
    
    def _process_result(self, text: str):
        """Process recognition result"""
        self.is_listening = False
        if self.callback:
            self.callback(text.lower().strip())  # Return lowercase text
    
    def stop_listening(self):
        """Stop listening for speech"""
        self.is_listening = False
        if self.listen_thread and self.listen_thread.is_alive():
            # Note: There's no clean way to stop a listening thread
            # The thread will finish when timeout is reached
            pass
    
    def is_busy(self) -> bool:
        """Check if currently listening"""
        return self.is_listening

class VoiceController:
    """Main voice controller that coordinates TTS and speech recognition"""
    def __init__(self):
        self.tts = TextToSpeech()
        self.speech = SpeechRecognition()
        self.is_enabled = TTS_AVAILABLE and SR_AVAILABLE
        self.is_speaking_clues = False
        self.is_waiting_for_answer = False
        
        # Voice commands for element mode
        self.element_commands = {
            "hydrogen": "Hydrogen",
            "oxygen": "Oxygen", 
            "gold": "Gold",
            "silver": "Silver",
            "iron": "Iron",
            "carbon": "Carbon",
            "nitrogen": "Nitrogen",
            "calcium": "Calcium",
            "sodium": "Sodium",
            "potassium": "Potassium",
            "aluminum": "Aluminum",
            "silicon": "Silicon",
            "copper": "Copper",
            "lithium": "Lithium",
            "helium": "Helium"
        }
        
        # Voice commands for country mode
        self.country_commands = {
            "united states": "United States",
            "america": "United States",
            "usa": "United States",
            "china": "China",
            "japan": "Japan", 
            "brazil": "Brazil",
            "india": "India",
            "russia": "Russia",
            "germany": "Germany",
            "france": "France",
            "united kingdom": "United Kingdom",
            "england": "United Kingdom",
            "britain": "United Kingdom",
            "uk": "United Kingdom",
            "australia": "Australia",
            "canada": "Canada",
            "mexico": "Mexico",
            "south africa": "South Africa",
            "egypt": "Egypt",
            "argentina": "Argentina"
        }
    
    def speak_clues(self, clues: List[str], on_complete: Optional[Callable] = None):
        """Speak all clues with natural pauses"""
        if not self.is_enabled or not clues:
            if on_complete:
                on_complete()
            return
        
        self.is_speaking_clues = True
        
        def speak_next_clue(index=0):
            if index < len(clues):
                # Clean the clue text for speech
                clue_text = clues[index]
                
                # Add introductory text for first clue
                if index == 0:
                    speech_text = f"Here are the clues. {clue_text}"
                else:
                    speech_text = clue_text
                
                # Speak the clue
                self.tts.speak(speech_text, lambda: self.root.after(1000, speak_next_clue, index + 1))
            else:
                # All clues spoken
                self.is_speaking_clues = False
                if on_complete:
                    on_complete()
        
        speak_next_clue()
    
    def listen_for_answer(self, game_mode: str, available_options: List[str], callback: Callable[[str], None]):
        """Listen for voice answer"""
        if not self.is_enabled:
            callback("")
            return
        
        self.is_waiting_for_answer = True
        
        # Provide voice instructions
        instruction_text = "Please say your answer now."
        if game_mode == "elements":
            instruction_text += " You can say the element name or click a button."
        else:
            instruction_text += " Please say the country name."
        
        self.tts.speak(instruction_text)
        
        # Start listening for speech
        self.speech.start_listening(
            lambda text: self._process_voice_answer(text, game_mode, available_options, callback),
            timeout=10
        )
    
    def _process_voice_answer(self, voice_text: str, game_mode: str, available_options: List[str], callback: Callable[[str]]):
        """Process voice answer and map to available options"""
        self.is_waiting_for_answer = False
        
        if not voice_text:
            callback("")
            return
        
        print(f"Voice input received: '{voice_text}'")
        
        # Map voice input to available options
        if game_mode == "elements":
            # For element mode, check if voice input matches any element name
            for option in available_options:
                if voice_text.lower() in option.lower() or option.lower() in voice_text.lower():
                    print(f"Matched element: {option}")
                    callback(option)
                    return
            
            # Check against known element commands
            for command, element_name in self.element_commands.items():
                if command in voice_text.lower():
                    print(f"Matched element command: {element_name}")
                    callback(element_name)
                    return
        
        elif game_mode == "countries":
            # For country mode, check against country commands
            for command, country_name in self.country_commands.items():
                if command in voice_text.lower():
                    print(f"Matched country command: {country_name}")
                    callback(country_name)
                    return
            
            # If no exact match, return the voice text as-is for country mode
            print(f"Using voice text directly: {voice_text.title()}")
            callback(voice_text.title())
            return
        
        # No match found
        print("No match found for voice input")
        callback("")
    
    def stop_all(self):
        """Stop all voice operations"""
        self.tts.stop()
        self.speech.stop_listening()
        self.is_speaking_clues = False
        self.is_waiting_for_answer = False
    
    def is_busy(self) -> bool:
        """Check if voice system is busy"""
        return self.tts.is_busy() or self.speech.is_busy() or self.is_speaking_clues
    
    def announce_game_start(self, game_mode: str):
        """Announce game start"""
        if not self.is_enabled:
            return
        
        if game_mode == "elements":
            self.tts.speak("Welcome to Periodic Table Mode. I will read clues about chemical elements. Listen carefully and select or say your answer.")
        else:
            self.tts.speak("Welcome to Country Mode. I will read clues about countries. Listen carefully and say or type your answer.")
    
    def announce_results(self, score: int, total: int, correct_pct: float):
        """Announce game results"""
        if not self.is_enabled:
            return
        
        if correct_pct >= 80:
            performance = "excellent"
        elif correct_pct >= 60:
            performance = "good"
        elif correct_pct >= 40:
            performance = "not bad"
        else:
            performance = "keep practicing"
        
        results_text = f"Game complete! You scored {score} out of {total}. That's {int(correct_pct)} percent. {performance}!"
        self.tts.speak(results_text)

# Example usage and testing
if __name__ == "__main__":
    print("Testing Voice Control System...")
    
    # Test TTS
    if TTS_AVAILABLE:
        print("Testing text-to-speech...")
        tts = TextToSpeech()
        tts.speak("Hello! This is a test of the text-to-speech system.")
        time.sleep(3)
    
    # Test Speech Recognition
    if SR_AVAILABLE:
        print("Testing speech recognition...")
        print("Please say something in the next 5 seconds...")
        sr = SpeechRecognition()
        
        def test_callback(text):
            print(f"Recognized: '{text}'")
        
        sr.start_listening(test_callback, timeout=5)
        time.sleep(6)
    
    print("Voice control test complete!")