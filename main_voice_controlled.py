import customtkinter as ctk
import json
import random
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import threading
import time
import math

# Import custom modules
from effects import (
    AnimatedFrame, AnimatedButton, ParticleSystem, 
    FloatingAnimation, PulseAnimation, TypewriterEffect,
    ConfettiEffect
)
from voice_control import VoiceController

class VoiceControlledGuessingGame:
    def __init__(self):
        # Set up the main window
        self.root = ctk.CTk()
        self.root.title("Premium Voice-Controlled Guessing Game")
        self.root.geometry("1400x900")
        self.root.resizable(False, False)
        
        # Set theme and appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Game variables
        self.current_mode = None
        self.current_question = 0
        self.score = 0
        self.wrong_answers = 0
        self.skipped_questions = 0
        self.game_results = []
        self.elements_data = []
        self.countries_data = []
        self.current_element = None
        self.current_country = None
        self.selected_clues = []
        self.particle_system = None
        self.voice_controller = None
        self.voice_enabled = True
        
        # Animation variables
        self.animation_queue = []
        self.current_animation = None
        
        # Load game data
        self.load_game_data()
        
        # Initialize voice controller
        try:
            self.voice_controller = VoiceController()
            self.voice_enabled = self.voice_controller.is_enabled
        except Exception as e:
            print(f"Voice control initialization failed: {e}")
            self.voice_enabled = False
        
        # Create main container
        self.main_container = AnimatedFrame(self.root, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create canvas for particle effects
        self.canvas = ctk.CTkCanvas(self.root, highlightthickness=0, bg='black')
        self.canvas.place(x=0, y=0, width=1, height=1)  # Hidden by default
        self.particle_system = ParticleSystem(self.canvas)
        
        # Create confetti effect system
        self.confetti = ConfettiEffect(self.canvas, 1400, 900)
        
        # Show title screen
        self.show_title_screen()
        
    def load_game_data(self):
        """Load elements and countries data from JSON files"""
        try:
            data_path = Path(__file__).parent / "data"
            
            # Load elements data
            with open(data_path / "elements_data.json", "r", encoding="utf-8") as f:
                elements_json = json.load(f)
                self.elements_data = elements_json["elements"]
            
            # Load countries data
            with open(data_path / "countries_data.json", "r", encoding="utf-8") as f:
                countries_json = json.load(f)
                self.countries_data = countries_json["countries"]
                
        except Exception as e:
            print(f"Error loading game data: {e}")
            self.create_sample_data()
    
    def create_sample_data(self):
        """Create sample data if JSON files are not found"""
        self.elements_data = [
            {
                "name": "Hydrogen",
                "symbol": "H",
                "atomic_number": 1,
                "clues": [
                    "I am the lightest element in the periodic table",
                    "My atomic number is 1 and I have one proton",
                    "I make up about 75% of the universe's elemental mass"
                ]
            },
            {
                "name": "Oxygen", 
                "symbol": "O",
                "atomic_number": 8,
                "clues": [
                    "I make up about 21% of Earth's atmosphere",
                    "Humans need me to breathe and survive",
                    "My atomic number is 8 and I have 8 protons"
                ]
            },
            {
                "name": "Gold",
                "symbol": "Au", 
                "atomic_number": 79,
                "clues": [
                    "I am a precious metal used for jewelry and currency",
                    "My chemical symbol Au comes from the Latin 'aurum'",
                    "I am one of the least reactive chemical elements"
                ]
            }
        ]
        
        self.countries_data = [
            {
                "name": "United States",
                "capital": "Washington, D.C.",
                "continent": "North America",
                "clues": [
                    "I have 50 states and a federal district as my capital",
                    "My flag has 13 stripes and 50 stars",
                    "I am the third largest country by area and population"
                ]
            },
            {
                "name": "Japan",
                "capital": "Tokyo",
                "continent": "Asia", 
                "clues": [
                    "I am an island nation in East Asia with four main islands",
                    "My capital is the world's most populous metropolitan area",
                    "I am known for my technology, anime, and sushi"
                ]
            },
            {
                "name": "Brazil",
                "capital": "Brasília",
                "continent": "South America",
                "clues": [
                    "I am the largest country in South America",
                    "My Amazon rainforest produces 20% of the world's oxygen",
                    "I speak Portuguese, unlike my Spanish-speaking neighbors"
                ]
            }
        ]
    
    def clear_screen(self, callback=None):
        """Clear all widgets from the main container with animation"""
        children = self.main_container.winfo_children()
        if not children:
            if callback:
                callback()
            return
        
        # Fade out animation
        for widget in children:
            if hasattr(widget, 'fade_out'):
                widget.fade_out(300, lambda: self._destroy_widgets(children, callback))
            else:
                widget.destroy()
                if callback:
                    callback()
    
    def _destroy_widgets(self, widgets, callback):
        """Destroy widgets after animation"""
        for widget in widgets:
            widget.destroy()
        if callback:
            callback()
    
    def show_title_screen(self):
        """Display the title screen with voice control options"""
        self.clear_screen()
        
        # Create main title frame
        title_frame = AnimatedFrame(
            self.main_container,
            fg_color="transparent",
            height=350
        )
        title_frame.pack(fill="x", pady=(0, 40))
        title_frame.fade_in(800)
        
        # Animated title
        title_label = ctk.CTkLabel(
            title_frame,
            text="🎯 VOICE-CONTROLLED GUESSING GAME",
            font=ctk.CTkFont(family="Arial", size=48, weight="bold"),
            text_color="#4A90E2"
        )
        title_label.pack(pady=(60, 10))
        
        # Voice control status
        voice_status = "🎤 Voice Control Enabled" if self.voice_enabled else "🔇 Voice Control Disabled"
        voice_color = "#27AE60" if self.voice_enabled else "#E74C3C"
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text=f"{voice_status}\nChallenge your knowledge with voice and interactive controls",
            font=ctk.CTkFont(family="Arial", size=18),
            text_color=voice_color
        )
        subtitle_label.pack()
        
        # Voice control instructions
        if self.voice_enabled:
            instructions_label = ctk.CTkLabel(
                title_frame,
                text="🗣️ Say 'Start Elements' or 'Start Countries' to begin with voice",
                font=ctk.CTkFont(family="Arial", size=14),
                text_color="#F39C12"
            )
            instructions_label.pack(pady=(10, 0))
        
        # Create mode selection frame
        mode_frame = AnimatedFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=25
        )
        mode_frame.pack(fill="both", expand=True, padx=50, pady=20)
        mode_frame.fade_in(1000)
        
        # Elements mode card
        elements_card = AnimatedFrame(
            mode_frame,
            fg_color="#34495E",
            corner_radius=20,
            height=280
        )
        elements_card.pack(fill="x", padx=30, pady=(30, 15))
        elements_card.fade_in(1200)
        
        elements_title = ctk.CTkLabel(
            elements_card,
            text="🧪 PERIODIC TABLE MODE",
            font=ctk.CTkFont(family="Arial", size=32, weight="bold"),
            text_color="#3498DB"
        )
        elements_title.pack(pady=(30, 15))
        
        elements_desc = ctk.CTkLabel(
            elements_card,
            text="Guess chemical elements from clues with multiple choice options\n🎤 Voice commands supported",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#BDC3C7"
        )
        elements_desc.pack(pady=(0, 25))
        
        elements_button = AnimatedButton(
            elements_card,
            text="🧬 Play Elements Mode",
            font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
            fg_color="#3498DB",
            hover_color="#2980B9",
            corner_radius=15,
            height=55,
            command=lambda: self.start_game("elements")
        )
        elements_button.pack(pady=(0, 30))
        
        # Countries mode card
        countries_card = AnimatedFrame(
            mode_frame,
            fg_color="#2C3E50",
            corner_radius=20,
            height=280
        )
        countries_card.pack(fill="x", padx=30, pady=(15, 30))
        countries_card.fade_in(1400)
        
        countries_title = ctk.CTkLabel(
            countries_card,
            text="🌍 COUNTRY MODE",
            font=ctk.CTkFont(family="Arial", size=32, weight="bold"),
            text_color="#E74C3C"
        )
        countries_title.pack(pady=(30, 15))
        
        countries_desc = ctk.CTkLabel(
            countries_card,
            text="Guess countries from clues by typing or speaking your answer\n🎤 Voice input supported",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#BDC3C7"
        )
        countries_desc.pack(pady=(0, 25))
        
        countries_button = AnimatedButton(
            countries_card,
            text="🏛️ Play Countries Mode",
            font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            corner_radius=15,
            height=55,
            command=lambda: self.start_game("countries")
        )
        countries_button.pack(pady=(0, 30))
        
        # Voice control toggle button
        if self.voice_enabled:
            voice_toggle_frame = AnimatedFrame(self.main_container, fg_color="transparent")
            voice_toggle_frame.pack(fill="x", padx=50, pady=(0, 20))
            voice_toggle_frame.fade_in(1600)
            
            self.voice_toggle = AnimatedButton(
                voice_toggle_frame,
                text="🔇 Mute Voice" if self.voice_enabled else "🎤 Enable Voice",
                font=ctk.CTkFont(family="Arial", size=14),
                fg_color="#95A5A6",
                hover_color="#7F8C8D",
                corner_radius=10,
                height=40,
                command=self.toggle_voice
            )
            self.voice_toggle.pack()
        
        # Start voice command listener for title screen
        if self.voice_enabled:
            self.listen_for_title_commands()
    
    def toggle_voice(self):
        """Toggle voice control on/off"""
        self.voice_enabled = not self.voice_enabled
        
        if self.voice_enabled and self.voice_controller:
            self.voice_toggle.configure(text="🔇 Mute Voice")
            self.listen_for_title_commands()
        else:
            self.voice_toggle.configure(text="🎤 Enable Voice")
            if self.voice_controller:
                self.voice_controller.stop_all()
    
    def listen_for_title_commands(self):
        """Listen for voice commands on title screen"""
        if not self.voice_enabled or not self.voice_controller:
            return
        
        def process_command(voice_text):
            if voice_text:
                if "elements" in voice_text.lower() or "element" in voice_text.lower():
                    print(f"Voice command detected: {voice_text}")
                    self.start_game("elements")
                elif "countries" in voice_text.lower() or "country" in voice_text.lower():
                    print(f"Voice command detected: {voice_text}")
                    self.start_game("countries")
                else:
                    # Continue listening
                    self.root.after(1000, self.listen_for_title_commands)
            else:
                # Continue listening
                self.root.after(1000, self.listen_for_title_commands)
        
        self.voice_controller.speech.start_listening(process_command, timeout=5)
    
    def start_game(self, mode):
        """Initialize and start the selected game mode with voice announcements"""
        self.current_mode = mode
        self.current_question = 0
        self.score = 0
        self.wrong_answers = 0
        self.skipped_questions = 0
        self.game_results = []
        
        # Announce game start
        if self.voice_enabled and self.voice_controller:
            self.voice_controller.announce_game_start(mode)
        
        # Fade out title screen and start game
        self.main_container.fade_out(500, lambda: self._start_game_mode(mode))
    
    def _start_game_mode(self, mode):
        """Start the specific game mode"""
        if mode == "elements":
            self.show_elements_question()
        else:
            self.show_countries_question()
    
    def show_elements_question(self):
        """Display a periodic table question with voice support"""
        self.clear_screen()
        
        if self.current_question >= 10:
            self.show_results()
            return
        
        # Select random element
        self.current_element = random.choice(self.elements_data)
        self.selected_clues = random.sample(self.current_element["clues"], 3)
        
        # Create main question frame
        question_frame = AnimatedFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=25
        )
        question_frame.pack(fill="both", expand=True, padx=20, pady=20)
        question_frame.fade_in(500)
        
        # Header with progress and voice status
        header_frame = AnimatedFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        header_frame.fade_in(700)
        
        # Voice status indicator
        voice_status_frame = ctk.CTkFrame(header_frame, fg_color="#27AE60", corner_radius=10)
        voice_status_frame.pack(side="left", padx=(0, 20))
        
        voice_status_label = ctk.CTkLabel(
            voice_status_frame,
            text="🎤 Voice Active" if self.voice_enabled else "🔇 Voice Muted",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color="white"
        )
        voice_status_label.pack(padx=10, pady=5)
        
        # Progress bar
        progress = (self.current_question / 10) * 100
        progress_frame = ctk.CTkFrame(header_frame, fg_color="#34495E", corner_radius=10)
        progress_frame.pack(fill="x", pady=(0, 10))
        
        progress_bar = ctk.CTkFrame(
            progress_frame,
            fg_color="#3498DB",
            corner_radius=10,
            width=int(400 * progress / 100),
            height=8
        )
        progress_bar.pack(side="left", padx=5, pady=5)
        
        question_number = ctk.CTkLabel(
            header_frame,
            text=f"Question {self.current_question + 1} of 10",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#7F8C8D"
        )
        question_number.pack(side="left")
        
        score_label = ctk.CTkLabel(
            header_frame,
            text=f"Score: {self.score}",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color="#27AE60"
        )
        score_label.pack(side="right")
        
        # Clues section with voice read button
        clues_frame = AnimatedFrame(
            question_frame,
            fg_color="#34495E",
            corner_radius=20
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        clues_frame.fade_in(900)
        
        # Clues header with voice controls
        clues_header = ctk.CTkFrame(clues_frame, fg_color="transparent")
        clues_header.pack(fill="x", padx=20, pady=(20, 15))
        
        clues_title = ctk.CTkLabel(
            clues_header,
            text="🔍 Clues",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#3498DB"
        )
        clues_title.pack(side="left")
        
        # Voice read button
        if self.voice_enabled:
            self.voice_read_btn = AnimatedButton(
                clues_header,
                text="🔊 Read Clues",
                font=ctk.CTkFont(family="Arial", size=12),
                fg_color="#27AE60",
                hover_color="#229954",
                corner_radius=10,
                height=30,
                command=self.read_clues_aloud
            )
            self.voice_read_btn.pack(side="right")
        
        # Display clues
        for i, clue in enumerate(self.selected_clues):
            clue_label = ctk.CTkLabel(
                clues_frame,
                text=f"• {clue}",
                font=ctk.CTkFont(family="Arial", size=15),
                text_color="#ECF0F1",
                wraplength=800,
                justify="left"
            )
            clue_label.pack(pady=(0, 12), padx=20)
            
            # Staggered animation for clues
            self.root.after(200 + i * 200, lambda l=clue_label: l.master.fade_in(300))
        
        # Answer options frame
        options_frame = AnimatedFrame(question_frame, fg_color="transparent")
        options_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        options_frame.fade_in(1100)
        
        # Question with voice instruction
        question_text = "Which element am I?"
        if self.voice_enabled:
            question_text += "\n🎤 You can say the element name or click a button"
        
        question_label = ctk.CTkLabel(
            options_frame,
            text=question_text,
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#F39C12"
        )
        question_label.pack(pady=(0, 25))
        
        # Generate wrong answers
        wrong_elements = [elem for elem in self.elements_data if elem != self.current_element]
        wrong_answers = random.sample(wrong_elements, 2)
        
        # Create answer buttons
        all_answers = [self.current_element] + wrong_answers
        random.shuffle(all_answers)
        
        self.answer_buttons = []
        self.available_options = [answer["name"] for answer in all_answers]
        
        for i, answer in enumerate(all_answers):
            btn = AnimatedButton(
                options_frame,
                text=answer["name"],
                font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
                fg_color="#3498DB",
                hover_color="#2980B9",
                corner_radius=12,
                height=55,
                command=lambda ans=answer: self.check_element_answer(ans)
            )
            btn.pack(fill="x", pady=(0, 15), padx=50)
            self.answer_buttons.append(btn)
            
            # Staggered button animation
            self.root.after(300 + i * 150, lambda b=btn: b.master.fade_in(200))
        
        # Voice instruction label
        if self.voice_enabled:
            voice_instruction = ctk.CTkLabel(
                options_frame,
                text="🎤 Say 'listen' to start voice recognition",
                font=ctk.CTkFont(family="Arial", size=14),
                text_color="#95A5A6"
            )
            voice_instruction.pack(pady=(10, 0))
            
            # Listen button
            listen_btn = AnimatedButton(
                options_frame,
                text="🎤 Start Voice Recognition",
                font=ctk.CTkFont(family="Arial", size=12),
                fg_color="#95A5A6",
                hover_color="#7F8C8D",
                corner_radius=10,
                height=35,
                command=self.start_voice_recognition
            )
            listen_btn.pack(pady=(10, 0))
        
        # Skip button
        skip_frame = AnimatedFrame(question_frame, fg_color="transparent")
        skip_frame.pack(fill="x", padx=30, pady=(0, 30))
        skip_frame.fade_in(1300)
        
        skip_button = AnimatedButton(
            skip_frame,
            text="⏭️ Skip Question",
            font=ctk.CTkFont(family="Arial", size=14),
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            corner_radius=12,
            height=45,
            command=self.skip_question
        )
        skip_button.pack()
        
        # Auto-read clues if voice is enabled
        if self.voice_enabled and self.voice_controller:
            self.root.after(2000, self.read_clues_aloud)
    
    def read_clues_aloud(self):
        """Read clues aloud using text-to-speech"""
        if not self.voice_enabled or not self.voice_controller:
            return
        
        # Disable the read button temporarily
        if hasattr(self, 'voice_read_btn'):
            self.voice_read_btn.configure(state="disabled", text="🔊 Reading...")
        
        # Read clues with callback to re-enable button
        def on_complete():
            if hasattr(self, 'voice_read_btn'):
                self.voice_read_btn.configure(state="normal", text="🔊 Read Clues")
            
            # After reading clues, offer voice input
            self.root.after(1000, self.offer_voice_input)
        
        self.voice_controller.speak_clues(self.selected_clues, on_complete)
    
    def offer_voice_input(self):
        """Offer voice input after reading clues"""
        if not self.voice_enabled or not self.voice_controller:
            return
        
        self.voice_controller.tts.speak(
            "You can now say your answer, click a button, or say skip to move to the next question."
        )
        
        # Start listening for voice answers
        self.start_voice_recognition()
    
    def start_voice_recognition(self):
        """Start listening for voice answers"""
        if not self.voice_enabled or not self.voice_controller:
            return
        
        # Disable answer buttons temporarily
        for btn in self.answer_buttons:
            btn.configure(state="disabled")
        
        # Start listening
        self.voice_controller.listen_for_answer(
            self.current_mode,
            self.available_options,
            self.process_voice_answer
        )
    
    def process_voice_answer(self, voice_answer: str):
        """Process voice answer and handle accordingly"""
        # Re-enable answer buttons
        for btn in self.answer_buttons:
            btn.configure(state="normal")
        
        if not voice_answer:
            # No answer detected
            if self.voice_enabled:
                self.voice_controller.tts.speak("I didn't catch that. Please try again or click a button.")
            return
        
        # Handle special commands
        if "skip" in voice_answer.lower():
            self.skip_question()
            return
        
        if "repeat" in voice_answer.lower() or "again" in voice_answer.lower():
            self.read_clues_aloud()
            return
        
        # Process the voice answer
        if self.current_mode == "elements":
            # Find matching element button
            for btn in self.answer_buttons:
                if voice_answer.lower() in btn.cget("text").lower():
                    btn.invoke()  # Click the button
                    return
            
            # If no exact match, try partial match
            for btn in self.answer_buttons:
                btn_text = btn.cget("text").lower()
                if any(word in btn_text for word in voice_answer.lower().split()):
                    btn.invoke()
                    return
        
        # If no match found
        if self.voice_enabled:
            self.voice_controller.tts.speak(f"I heard '{voice_answer}'. Please try again or click a button.")
    
    def show_countries_question(self):
        """Display a country question with voice support"""
        self.clear_screen()
        
        if self.current_question >= 10:
            self.show_results()
            return
        
        # Select random country
        self.current_country = random.choice(self.countries_data)
        self.selected_clues = random.sample(self.current_country["clues"], 3)
        
        # Create main question frame
        question_frame = AnimatedFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=25
        )
        question_frame.pack(fill="both", expand=True, padx=20, pady=20)
        question_frame.fade_in(500)
        
        # Header with progress and voice status
        header_frame = AnimatedFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        header_frame.fade_in(700)
        
        # Voice status indicator
        voice_status_frame = ctk.CTkFrame(header_frame, fg_color="#E74C3C", corner_radius=10)
        voice_status_frame.pack(side="left", padx=(0, 20))
        
        voice_status_label = ctk.CTkLabel(
            voice_status_frame,
            text="🎤 Voice Active" if self.voice_enabled else "🔇 Voice Muted",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color="white"
        )
        voice_status_label.pack(padx=10, pady=5)
        
        # Progress bar
        progress = (self.current_question / 10) * 100
        progress_frame = ctk.CTkFrame(header_frame, fg_color="#2C3E50", corner_radius=10)
        progress_frame.pack(fill="x", pady=(0, 10))
        
        progress_bar = ctk.CTkFrame(
            progress_frame,
            fg_color="#E74C3C",
            corner_radius=10,
            width=int(400 * progress / 100),
            height=8
        )
        progress_bar.pack(side="left", padx=5, pady=5)
        
        question_number = ctk.CTkLabel(
            header_frame,
            text=f"Question {self.current_question + 1} of 10",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#7F8C8D"
        )
        question_number.pack(side="left")
        
        score_label = ctk.CTkLabel(
            header_frame,
            text=f"Score: {self.score}",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color="#27AE60"
        )
        score_label.pack(side="right")
        
        # Clues section with voice read button
        clues_frame = AnimatedFrame(
            question_frame,
            fg_color="#2C3E50",
            corner_radius=20
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        clues_frame.fade_in(900)
        
        # Clues header with voice controls
        clues_header = ctk.CTkFrame(clues_frame, fg_color="transparent")
        clues_header.pack(fill="x", padx=20, pady=(20, 15))
        
        clues_title = ctk.CTkLabel(
            clues_header,
            text="🌍 Clues",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#E74C3C"
        )
        clues_title.pack(side="left")
        
        # Voice read button
        if self.voice_enabled:
            self.voice_read_btn = AnimatedButton(
                clues_header,
                text="🔊 Read Clues",
                font=ctk.CTkFont(family="Arial", size=12),
                fg_color="#E74C3C",
                hover_color="#C0392B",
                corner_radius=10,
                height=30,
                command=self.read_clues_aloud
            )
            self.voice_read_btn.pack(side="right")
        
        # Display clues
        for i, clue in enumerate(self.selected_clues):
            clue_label = ctk.CTkLabel(
                clues_frame,
                text=f"• {clue}",
                font=ctk.CTkFont(family="Arial", size=15),
                text_color="#ECF0F1",
                wraplength=800,
                justify="left"
            )
            clue_label.pack(pady=(0, 12), padx=25)
            
            # Staggered animation for clues
            self.root.after(200 + i * 200, lambda l=clue_label: l.master.fade_in(300))
        
        # Input section with voice support
        input_frame = AnimatedFrame(question_frame, fg_color="transparent")
        input_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        input_frame.fade_in(1100)
        
        # Question with voice instruction
        question_text = "Which country am I?"
        if self.voice_enabled:
            question_text += "\n🎤 Say the country name or type your answer"
        
        question_label = ctk.CTkLabel(
            input_frame,
            text=question_text,
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#F39C12"
        )
        question_label.pack(pady=(0, 25))
        
        # Enhanced answer entry
        self.answer_entry = ctk.CTkEntry(
            input_frame,
            font=ctk.CTkFont(family="Arial", size=18),
            placeholder_text="Type your answer here...",
            corner_radius=15,
            height=60,
            border_width=2,
            border_color="#34495E"
        )
        self.answer_entry.pack(fill="x", padx=50, pady=(0, 25))
        self.answer_entry.bind("<Return>", lambda e: self.check_country_answer())
        
        # Voice controls
        if self.voice_enabled:
            voice_controls_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
            voice_controls_frame.pack(fill="x", padx=50, pady=(0, 15))
            
            # Listen button
            listen_btn = AnimatedButton(
                voice_controls_frame,
                text="🎤 Start Voice Recognition",
                font=ctk.CTkFont(family="Arial", size=12),
                fg_color="#95A5A6",
                hover_color="#7F8C8D",
                corner_radius=10,
                height=35,
                command=self.start_voice_recognition
            )
            listen_btn.pack(side="left", padx=(0, 10))
            
            # Repeat clues button
            repeat_btn = AnimatedButton(
                voice_controls_frame,
                text="🔁 Repeat Clues",
                font=ctk.CTkFont(family="Arial", size=12),
                fg_color="#95A5A6",
                hover_color="#7F8C8D",
                corner_radius=10,
                height=35,
                command=self.read_clues_aloud
            )
            repeat_btn.pack(side="left")
        
        # Submit and skip buttons
        button_frame = AnimatedFrame(input_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=50)
        button_frame.fade_in(1300)
        
        submit_button = AnimatedButton(
            button_frame,
            text="✅ Submit Answer",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#27AE60",
            hover_color="#229954",
            corner_radius=15,
            height=50,
            command=self.check_country_answer
        )
        submit_button.pack(side="left", expand=True, padx=(0, 15))
        
        skip_button = AnimatedButton(
            button_frame,
            text="⏭️ Skip Question",
            font=ctk.CTkFont(family="Arial", size=16),
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            corner_radius=15,
            height=50,
            command=self.skip_question
        )
        skip_button.pack(side="right", expand=True, padx=(15, 0))
        
        # Auto-read clues if voice is enabled
        if self.voice_enabled and self.voice_controller:
            self.root.after(2000, self.read_clues_aloud)
    
    def check_element_answer(self, selected_answer):
        """Check if the selected element answer is correct with voice feedback"""
        is_correct = selected_answer == self.current_element
        
        # Create particle effect
        if is_correct:
            self.create_success_effect()
            self.score += 1
            message = "🎉 Correct! Amazing!"
            voice_message = "Excellent! That is correct!"
        else:
            self.create_error_effect()
            self.wrong_answers += 1
            message = f"❌ Wrong! The correct answer was {self.current_element['name']}"
            voice_message = f"Sorry, that's incorrect. The correct answer is {self.current_element['name']}"
        
        # Record result
        self.game_results.append({
            "question": self.current_question + 1,
            "user_answer": selected_answer["name"],
            "correct_answer": self.current_element["name"],
            "result": "Correct" if is_correct else "Wrong",
            "clues": self.selected_clues
        })
        
        # Show enhanced feedback
        self.show_enhanced_feedback(is_correct, message)
        
        # Voice feedback
        if self.voice_enabled and self.voice_controller:
            self.voice_controller.tts.speak(voice_message)
        
        self.root.after(3000, self.next_question)
    
    def check_country_answer(self):
        """Check if the typed country answer is correct with voice feedback"""
        user_answer = self.answer_entry.get().strip()
        
        if not user_answer:
            if self.voice_enabled:
                self.voice_controller.tts.speak("Please enter an answer or use voice input.")
            return
        
        is_correct = user_answer.lower() == self.current_country["name"].lower()
        
        # Create particle effect
        if is_correct:
            self.create_success_effect()
            self.score += 1
            message = "🎉 Correct! Well done!"
            voice_message = "Perfect! That is correct!"
        else:
            self.create_error_effect()
            self.wrong_answers += 1
            message = f"❌ Wrong! The correct answer was {self.current_country['name']}"
            voice_message = f"Sorry, that's incorrect. The correct answer is {self.current_country['name']}"
        
        # Record result
        self.game_results.append({
            "question": self.current_question + 1,
            "user_answer": user_answer,
            "correct_answer": self.current_country["name"],
            "result": "Correct" if is_correct else "Wrong",
            "clues": self.selected_clues
        })
        
        # Show enhanced feedback
        self.show_enhanced_feedback(is_correct, message)
        
        # Voice feedback
        if self.voice_enabled and self.voice_controller:
            self.voice_controller.tts.speak(voice_message)
        
        self.root.after(3000, self.next_question)
    
    def skip_question(self):
        """Skip the current question with voice feedback"""
        self.skipped_questions += 1
        
        # Record result
        if self.current_mode == "elements":
            correct_answer = self.current_element["name"]
        else:
            correct_answer = self.current_country["name"]
        
        self.game_results.append({
            "question": self.current_question + 1,
            "user_answer": "Skipped",
            "correct_answer": correct_answer,
            "result": "Skipped",
            "clues": self.selected_clues
        })
        
        # Voice feedback
        if self.voice_enabled and self.voice_controller:
            self.voice_controller.tts.speak("Question skipped.")
        
        self.show_enhanced_feedback(None, "⏭️ Question skipped")
        self.root.after(2500, self.next_question)
    
    def create_success_effect(self):
        """Create success particle effect with confetti"""
        # Show canvas for particle effects
        self.canvas.place(x=0, y=0, width=self.root.winfo_width(), height=self.root.winfo_height())
        self.canvas.configure(bg='')
        
        # Create golden explosion effect
        center_x = self.root.winfo_width() // 2
        center_y = self.root.winfo_height() // 2
        self.particle_system.create_explosion(center_x, center_y, 30, "#FFD700")
        self.particle_system.start()
        
        # Add confetti
        self.confetti.start()
        
        # Hide canvas after effect
        self.root.after(3000, lambda: self.canvas.place(x=0, y=0, width=1, height=1))
    
    def create_error_effect(self):
        """Create error particle effect"""
        # Show canvas for particle effects
        self.canvas.place(x=0, y=0, width=self.root.winfo_width(), height=self.root.winfo_height())
        self.canvas.configure(bg='')
        
        # Create red explosion effect
        center_x = self.root.winfo_width() // 2
        center_y = self.root.winfo_height() // 2
        self.particle_system.create_explosion(center_x, center_y, 20, "#E74C3C")
        self.particle_system.start()
        
        # Hide canvas after effect
        self.root.after(2000, lambda: self.canvas.place(x=0, y=0, width=1, height=1))
    
    def show_enhanced_feedback(self, is_correct, message):
        """Show enhanced feedback with animations"""
        # Disable all answer buttons
        if hasattr(self, 'answer_buttons'):
            for btn in self.answer_buttons:
                btn.configure(state="disabled")
        
        # Create enhanced feedback popup
        feedback_frame = AnimatedFrame(
            self.root,
            fg_color="#2B2B2B",
            corner_radius=20
        )
        feedback_frame.place(relx=0.5, rely=0.5, anchor="center")
        feedback_frame.fade_in(300)
        
        # Choose color and icon based on result
        if is_correct is True:
            color = "#27AE60"
            bg_color = "#145A32"
            icon = "🎉"
        elif is_correct is False:
            color = "#E74C3C"
            bg_color = "#641E16"
            icon = "❌"
        else:  # Skipped
            color = "#95A5A6"
            bg_color = "#424949"
            icon = "⏭️"
        
        feedback_label = ctk.CTkLabel(
            feedback_frame,
            text=f"{icon} {message}",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=color
        )
        feedback_label.pack(padx=50, pady=30)
        
        # Auto-remove feedback after delay
        self.root.after(2500, feedback_frame.fade_out(300, feedback_frame.destroy))
    
    def next_question(self):
        """Move to the next question with animation"""
        self.current_question += 1
        
        # Fade out current question
        self.main_container.fade_out(300, self._show_next_question)
    
    def _show_next_question(self):
        """Show the next question"""
        if self.current_mode == "elements":
            self.show_elements_question()
        else:
            self.show_countries_question()
    
    def show_results(self):
        """Display the enhanced game results screen with voice announcements"""
        self.clear_screen()
        
        # Create results frame
        results_frame = AnimatedFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=25
        )
        results_frame.pack(fill="both", expand=True, padx=20, pady=20)
        results_frame.fade_in(500)
        
        # Results header with celebration effect
        header_frame = AnimatedFrame(results_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        header_frame.fade_in(700)
        
        results_title = ctk.CTkLabel(
            header_frame,
            text="🎊 GAME COMPLETED! 🎊",
            font=ctk.CTkFont(family="Arial", size=36, weight="bold"),
            text_color="#F39C12"
        )
        results_title.pack()
        
        # Create celebration effect
        self.create_success_effect()
        
        # Calculate results
        total_questions = self.score + self.wrong_answers + self.skipped_questions
        correct_pct = (self.score / total_questions * 100) if total_questions > 0 else 0
        
        # Announce results via voice
        if self.voice_enabled and self.voice_controller:
            self.voice_controller.announce_results(self.score, total_questions, correct_pct)
        
        # Score summary with enhanced styling
        summary_frame = AnimatedFrame(
            results_frame,
            fg_color="#34495E",
            corner_radius=20
        )
        summary_frame.pack(fill="x", padx=30, pady=(0, 30))
        summary_frame.fade_in(900)
        
        summary_label = ctk.CTkLabel(
            summary_frame,
            text=f"Final Score: {self.score}/{total_questions} ({correct_pct:.1f}%)",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#27AE60"
        )
        summary_label.pack(pady=(25, 15))
        
        # Performance message
        if correct_pct >= 80:
            performance_msg = "🌟 Excellent! You're a genius!"
        elif correct_pct >= 60:
            performance_msg = "👏 Good job! Well done!"
        elif correct_pct >= 40:
            performance_msg = "👍 Not bad! Keep practicing!"
        else:
            performance_msg = "💪 Keep trying! You'll get better!"
        
        performance_label = ctk.CTkLabel(
            summary_frame,
            text=performance_msg,
            font=ctk.CTkFont(family="Arial", size=18),
            text_color="#F39C12"
        )
        performance_label.pack(pady=(0, 20))
        
        # Detailed stats with icons
        stats_frame = AnimatedFrame(summary_frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=(0, 25))
        stats_frame.fade_in(1100)
        
        # Correct answers
        correct_frame = ctk.CTkFrame(stats_frame, fg_color="#27AE60", corner_radius=15)
        correct_frame.pack(side="left", expand=True, padx=8, pady=8)
        ctk.CTkLabel(
            correct_frame,
            text="✅ Correct\n🎯",
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            text_color="white"
        ).pack(pady=15)
        ctk.CTkLabel(
            correct_frame,
            text=str(self.score),
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="white"
        ).pack(pady=(0, 15))
        
        # Wrong answers
        wrong_frame = ctk.CTkFrame(stats_frame, fg_color="#E74C3C", corner_radius=15)
        wrong_frame.pack(side="left", expand=True, padx=8, pady=8)
        ctk.CTkLabel(
            wrong_frame,
            text="❌ Wrong\n🤔",
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            text_color="white"
        ).pack(pady=15)
        ctk.CTkLabel(
            wrong_frame,
            text=str(self.wrong_answers),
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="white"
        ).pack(pady=(0, 15))
        
        # Skipped questions
        skipped_frame = ctk.CTkFrame(stats_frame, fg_color="#95A5A6", corner_radius=15)
        skipped_frame.pack(side="left", expand=True, padx=8, pady=8)
        ctk.CTkLabel(
            skipped_frame,
            text="⏭️ Skipped\n🤷",
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            text_color="white"
        ).pack(pady=15)
        ctk.CTkLabel(
            skipped_frame,
            text=str(self.skipped_questions),
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="white"
        ).pack(pady=(0, 15))
        
        # Action buttons with enhanced styling
        button_frame = AnimatedFrame(results_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=30, pady=(0, 30))
        button_frame.fade_in(1500)
        
        restart_button = AnimatedButton(
            button_frame,
            text="🔄 Play Again",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#3498DB",
            hover_color="#2980B9",
            corner_radius=15,
            height=55,
            command=lambda: self.main_container.fade_out(300, self.show_title_screen)
        )
        restart_button.pack(side="left", expand=True, padx=(0, 15))
        
        exit_button = AnimatedButton(
            button_frame,
            text="❌ Exit Game",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            corner_radius=15,
            height=55,
            command=self.root.quit
        )
        exit_button.pack(side="right", expand=True, padx=(15, 0))
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

if __name__ == "__main__":
    game = VoiceControlledGuessingGame()
    game.run()