import customtkinter as ctk
import json
import random
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import threading
import time
import math
from PIL import Image, ImageDraw
import numpy as np

class AnimatedFrame(ctk.CTkFrame):
    """Custom frame with animation capabilities"""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.animation_active = False
        self.current_opacity = 1.0
        
    def fade_in(self, duration=500, callback=None):
        """Fade in animation"""
        self.animation_active = True
        steps = 20
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                opacity = step / steps
                self.current_opacity = opacity
                self.configure(fg_color=self.apply_opacity(self.cget("fg_color"), opacity))
                self.after(step_duration, animate, step + 1)
            else:
                self.animation_active = False
                if callback:
                    callback()
        
        animate()
    
    def fade_out(self, duration=500, callback=None):
        """Fade out animation"""
        self.animation_active = True
        steps = 20
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                opacity = 1 - (step / steps)
                self.current_opacity = opacity
                self.configure(fg_color=self.apply_opacity(self.cget("fg_color"), opacity))
                self.after(step_duration, animate, step + 1)
            else:
                self.animation_active = False
                if callback:
                    callback()
        
        animate()
    
    def slide_in(self, direction="right", duration=500, callback=None):
        """Slide in animation from specified direction"""
        self.animation_active = True
        original_x = self.winfo_x()
        original_y = self.winfo_y()
        
        # Set initial position based on direction
        if direction == "right":
            self.place(x=self.master.winfo_width(), y=original_y)
            target_x = original_x
        elif direction == "left":
            self.place(x=-self.winfo_width(), y=original_y)
            target_x = original_x
        elif direction == "up":
            self.place(x=original_x, y=-self.winfo_height())
            target_y = original_y
        elif direction == "down":
            self.place(x=original_x, y=self.master.winfo_height())
            target_y = original_y
        
        steps = 30
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                progress = step / steps
                
                if direction in ["right", "left"]:
                    current_x = self.winfo_x() + (target_x - self.winfo_x()) * progress
                    self.place(x=current_x, y=original_y)
                else:
                    current_y = self.winfo_y() + (target_y - self.winfo_y()) * progress
                    self.place(x=original_x, y=current_y)
                
                self.after(step_duration, animate, step + 1)
            else:
                self.animation_active = False
                if callback:
                    callback()
        
        animate()
    
    def apply_opacity(self, color, opacity):
        """Apply opacity to a color"""
        # This is a simplified implementation
        # In a real implementation, you'd convert hex to RGB and apply opacity
        return color

class ParticleSystem:
    """Simple particle system for visual effects"""
    def __init__(self, canvas):
        self.canvas = canvas
        self.particles = []
        self.active = False
    
    def create_particle(self, x, y, color="#FFD700", size=3, velocity=None):
        """Create a single particle"""
        if velocity is None:
            velocity = [random.uniform(-2, 2), random.uniform(-2, 2)]
        
        particle = {
            'id': self.canvas.create_oval(x-size, y-size, x+size, y+size, fill=color, outline=""),
            'x': x,
            'y': y,
            'vx': velocity[0],
            'vy': velocity[1],
            'life': 100,
            'max_life': 100
        }
        self.particles.append(particle)
    
    def create_explosion(self, x, y, count=20, color="#FFD700"):
        """Create explosion effect"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 5)
            velocity = [math.cos(angle) * speed, math.sin(angle) * speed]
            self.create_particle(x, y, color, random.randint(2, 5), velocity)
    
    def update(self):
        """Update all particles"""
        if not self.active:
            return
            
        for particle in self.particles[:]:
            # Update position
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1  # gravity
            particle['life'] -= 2
            
            # Update canvas
            size = max(1, int(3 * particle['life'] / particle['max_life']))
            self.canvas.coords(
                particle['id'],
                particle['x']-size, particle['y']-size,
                particle['x']+size, particle['y']+size
            )
            
            # Fade out
            opacity = particle['life'] / particle['max_life']
            color = f"#{int(255*opacity):02X}{int(215*opacity):02X}{int(0*opacity):02X}"
            self.canvas.itemconfig(particle['id'], fill=color)
            
            # Remove dead particles
            if particle['life'] <= 0:
                self.canvas.delete(particle['id'])
                self.particles.remove(particle)
        
        if self.particles:
            self.canvas.after(50, self.update)
        else:
            self.active = False
    
    def start(self):
        """Start particle system"""
        if not self.active:
            self.active = True
            self.update()

class AnimatedButton(ctk.CTkButton):
    """Custom button with hover animations"""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.default_fg_color = kwargs.get('fg_color', '#3498DB')
        self.hover_fg_color = kwargs.get('hover_color', '#2980B9')
        self.animation_steps = 10
        
        self.bind('<Enter>', self.on_hover)
        self.bind('<Leave>', self.on_leave)
    
    def on_hover(self, event):
        """Handle hover animation"""
        self.animate_color(self.default_fg_color, self.hover_fg_color)
    
    def on_leave(self, event):
        """Handle leave animation"""
        self.animate_color(self.hover_fg_color, self.default_fg_color)
    
    def animate_color(self, start_color, end_color):
        """Animate between colors"""
        # Color animation implementation would go here
        # For now, we'll just set the final color
        self.configure(fg_color=end_color)

class EnhancedGuessingGame:
    def __init__(self):
        # Set up the main window
        self.root = ctk.CTk()
        self.root.title("Premium Guessing Game - Enhanced Edition")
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
        
        # Animation variables
        self.animation_queue = []
        self.current_animation = None
        
        # Load game data
        self.load_game_data()
        
        # Create main container
        self.main_container = AnimatedFrame(self.root, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create canvas for particle effects
        self.canvas = ctk.CTkCanvas(self.root, highlightthickness=0, bg='black')
        self.canvas.place(x=0, y=0, width=1, height=1)  # Hidden by default
        self.particle_system = ParticleSystem(self.canvas)
        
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
        """Display the title screen with enhanced animations"""
        self.clear_screen()
        
        # Create main title frame with gradient effect
        title_frame = AnimatedFrame(
            self.main_container,
            fg_color="transparent",
            height=350
        )
        title_frame.pack(fill="x", pady=(0, 40))
        title_frame.fade_in(800)
        
        # Animated title with gradient text effect
        title_label = ctk.CTkLabel(
            title_frame,
            text="🎯 PREMIUM GUESSING GAME",
            font=ctk.CTkFont(family="Arial", size=52, weight="bold"),
            text_color="#4A90E2"
        )
        title_label.pack(pady=(60, 10))
        
        # Add subtitle with typing animation effect
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Challenge your knowledge with two exciting game modes",
            font=ctk.CTkFont(family="Arial", size=18),
            text_color="#7F8C8D"
        )
        subtitle_label.pack()
        
        # Create mode selection with staggered animations
        mode_frame = AnimatedFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=25
        )
        mode_frame.pack(fill="both", expand=True, padx=50, pady=20)
        mode_frame.fade_in(1000)
        
        # Elements mode card with hover effects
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
            text="Guess chemical elements from clues with multiple choice options",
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
        
        # Countries mode card with different styling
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
            text="Guess countries from clues by typing your answer",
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
        
        # Add floating particles effect
        self.create_floating_particles()
    
    def create_floating_particles(self):
        """Create floating particle effects"""
        # This would create subtle floating particles in the background
        # Implementation would depend on the specific effect desired
        pass
    
    def start_game(self, mode):
        """Initialize and start the selected game mode with animation"""
        self.current_mode = mode
        self.current_question = 0
        self.score = 0
        self.wrong_answers = 0
        self.skipped_questions = 0
        self.game_results = []
        
        # Fade out title screen and start game
        self.main_container.fade_out(300, lambda: self._start_game_mode(mode))
    
    def _start_game_mode(self, mode):
        """Start the specific game mode"""
        if mode == "elements":
            self.show_elements_question()
        else:
            self.show_countries_question()
    
    def show_elements_question(self):
        """Display a periodic table question with enhanced UI"""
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
        
        # Header with progress
        header_frame = AnimatedFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        header_frame.fade_in(700)
        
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
        
        # Clues section with enhanced styling
        clues_frame = AnimatedFrame(
            question_frame,
            fg_color="#34495E",
            corner_radius=20
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        clues_frame.fade_in(900)
        
        clues_title = ctk.CTkLabel(
            clues_frame,
            text="🔍 Clues",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#3498DB"
        )
        clues_title.pack(pady=(25, 20))
        
        # Animate clues appearing one by one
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
        
        # Answer options with enhanced styling
        options_frame = AnimatedFrame(question_frame, fg_color="transparent")
        options_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        options_frame.fade_in(1100)
        
        question_label = ctk.CTkLabel(
            options_frame,
            text="Which element am I?",
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#F39C12"
        )
        question_label.pack(pady=(0, 25))
        
        # Generate wrong answers
        wrong_elements = [elem for elem in self.elements_data if elem != self.current_element]
        wrong_answers = random.sample(wrong_elements, 2)
        
        # Create animated answer buttons
        all_answers = [self.current_element] + wrong_answers
        random.shuffle(all_answers)
        
        self.answer_buttons = []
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
        
        # Skip button with enhanced styling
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
    
    def show_countries_question(self):
        """Display a country question with enhanced UI"""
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
        
        # Header with progress
        header_frame = AnimatedFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        header_frame.fade_in(700)
        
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
        
        # Clues section with enhanced styling
        clues_frame = AnimatedFrame(
            question_frame,
            fg_color="#2C3E50",
            corner_radius=20
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        clues_frame.fade_in(900)
        
        clues_title = ctk.CTkLabel(
            clues_frame,
            text="🌍 Clues",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#E74C3C"
        )
        clues_title.pack(pady=(25, 20))
        
        # Animate clues appearing one by one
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
        
        # Input section with enhanced styling
        input_frame = AnimatedFrame(question_frame, fg_color="transparent")
        input_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        input_frame.fade_in(1100)
        
        question_label = ctk.CTkLabel(
            input_frame,
            text="Which country am I?",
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
    
    def check_element_answer(self, selected_answer):
        """Check if the selected element answer is correct with enhanced feedback"""
        is_correct = selected_answer == self.current_element
        
        # Create particle effect
        if is_correct:
            self.create_success_effect()
            self.score += 1
            message = "🎉 Correct! Amazing!"
        else:
            self.create_error_effect()
            self.wrong_answers += 1
            message = f"❌ Wrong! The answer was {self.current_element['name']}"
        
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
        self.root.after(2500, self.next_question)
    
    def check_country_answer(self):
        """Check if the typed country answer is correct with enhanced feedback"""
        user_answer = self.answer_entry.get().strip()
        
        if not user_answer:
            return
        
        is_correct = user_answer.lower() == self.current_country["name"].lower()
        
        # Create particle effect
        if is_correct:
            self.create_success_effect()
            self.score += 1
            message = "🎉 Correct! Well done!"
        else:
            self.create_error_effect()
            self.wrong_answers += 1
            message = f"❌ Wrong! The answer was {self.current_country['name']}"
        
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
        self.root.after(2500, self.next_question)
    
    def skip_question(self):
        """Skip the current question with animation"""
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
        
        self.show_enhanced_feedback(None, "⏭️ Question skipped")
        self.root.after(2000, self.next_question)
    
    def create_success_effect(self):
        """Create success particle effect"""
        # Show canvas for particle effects
        self.canvas.place(x=0, y=0, width=self.root.winfo_width(), height=self.root.winfo_height())
        self.canvas.configure(bg='')
        
        # Create golden explosion effect
        center_x = self.root.winfo_width() // 2
        center_y = self.root.winfo_height() // 2
        self.particle_system.create_explosion(center_x, center_y, 30, "#FFD700")
        self.particle_system.start()
        
        # Hide canvas after effect
        self.root.after(2000, lambda: self.canvas.place(x=0, y=0, width=1, height=1))
    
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
        """Display the enhanced game results screen"""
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
        
        # Score summary with enhanced styling
        summary_frame = AnimatedFrame(
            results_frame,
            fg_color="#34495E",
            corner_radius=20
        )
        summary_frame.pack(fill="x", padx=30, pady=(0, 30))
        summary_frame.fade_in(900)
        
        # Calculate percentages
        total_questions = self.score + self.wrong_answers + self.skipped_questions
        correct_pct = (self.score / total_questions * 100) if total_questions > 0 else 0
        
        summary_label = ctk.CTkLabel(
            summary_frame,
            text=f"Final Score: {self.score}/{total_questions} ({correct_pct:.1f}%)",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#27AE60"
        )
        summary_label.pack(pady=(25, 15))
        
        # Performance message based on score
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
        
        # Detailed results table
        table_frame = AnimatedFrame(
            results_frame,
            fg_color="#2C3E50",
            corner_radius=20
        )
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        table_frame.fade_in(1300)
        
        # Create scrollable frame for results
        scrollable_frame = ctk.CTkScrollableFrame(
            table_frame,
            fg_color="transparent",
            height=300
        )
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Table header
        header_labels = ["Q#", "Your Answer", "Correct Answer", "Result"]
        for i, header in enumerate(header_labels):
            label = ctk.CTkLabel(
                scrollable_frame,
                text=header,
                font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                text_color="#F39C12"
            )
            label.grid(row=0, column=i, padx=10, pady=10, sticky="ew")
        
        # Table data
        for i, result in enumerate(self.game_results):
            row = i + 1
            
            # Question number with background
            q_frame = ctk.CTkFrame(scrollable_frame, fg_color="#34495E", corner_radius=5)
            q_frame.grid(row=row, column=0, padx=5, pady=2, sticky="nsew")
            q_num = ctk.CTkLabel(
                q_frame,
                text=str(result["question"]),
                font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                text_color="#ECF0F1"
            )
            q_num.pack(pady=5)
            
            # User answer
            user_frame = ctk.CTkFrame(scrollable_frame, fg_color="#34495E", corner_radius=5)
            user_frame.grid(row=row, column=1, padx=5, pady=2, sticky="nsew")
            user_ans = ctk.CTkLabel(
                user_frame,
                text=result["user_answer"],
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#ECF0F1",
                wraplength=200
            )
            user_ans.pack(pady=5)
            
            # Correct answer
            correct_frame = ctk.CTkFrame(scrollable_frame, fg_color="#34495E", corner_radius=5)
            correct_frame.grid(row=row, column=2, padx=5, pady=2, sticky="nsew")
            correct_ans = ctk.CTkLabel(
                correct_frame,
                text=result["correct_answer"],
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#ECF0F1",
                wraplength=200
            )
            correct_ans.pack(pady=5)
            
            # Result with color coding
            result_colors = {
                "Correct": "#27AE60",
                "Wrong": "#E74C3C", 
                "Skipped": "#95A5A6"
            }
            result_frame = ctk.CTkFrame(scrollable_frame, fg_color="#34495E", corner_radius=5)
            result_frame.grid(row=row, column=3, padx=5, pady=2, sticky="nsew")
            result_label = ctk.CTkLabel(
                result_frame,
                text=result["result"],
                font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                text_color=result_colors.get(result["result"], "#ECF0F1")
            )
            result_label.pack(pady=5)
        
        # Configure grid weights
        for i in range(4):
            scrollable_frame.grid_columnconfigure(i, weight=1)
        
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
    game = EnhancedGuessingGame()
    game.run()