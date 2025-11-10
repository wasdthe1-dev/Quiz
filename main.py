import customtkinter as ctk
import json
import random
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import threading
import time

class GuessingGame:
    def __init__(self):
        # Set up the main window
        self.root = ctk.CTk()
        self.root.title("Guessing Game")
        self.root.geometry("1400x800")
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
        
        # Load game data
        self.load_game_data()
        
        # Create main container
        self.main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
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
            # Create sample data if files not found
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
    
    def clear_screen(self):
        """Clear all widgets from the main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_title_screen(self):
        """Display the title screen with game mode selection"""
        self.clear_screen()
        
        # Title frame with gradient background effect
        title_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="transparent",
            height=300
        )
        title_frame.pack(fill="x", pady=(0, 40))
        
        # Game title with premium styling
        title_label = ctk.CTkLabel(
            title_frame,
            text="🎯 GUESSING GAME",
            font=ctk.CTkFont(family="Arial", size=48, weight="bold"),
            text_color="#4A90E2"
        )
        title_label.pack(pady=(60, 20))
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Challenge your knowledge with two exciting game modes",
            font=ctk.CTkFont(family="Arial", size=18),
            text_color="#7F8C8D"
        )
        subtitle_label.pack()
        
        # Mode selection frame
        mode_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=20
        )
        mode_frame.pack(fill="both", expand=True, padx=50, pady=20)
        
        # Elements mode card
        elements_card = ctk.CTkFrame(
            mode_frame,
            fg_color="#34495E",
            corner_radius=15,
            height=250
        )
        elements_card.pack(fill="x", padx=30, pady=(30, 15))
        
        elements_title = ctk.CTkLabel(
            elements_card,
            text="🧪 PERIODIC TABLE MODE",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#3498DB"
        )
        elements_title.pack(pady=(20, 10))
        
        elements_desc = ctk.CTkLabel(
            elements_card,
            text="Guess chemical elements from clues with multiple choice options",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#BDC3C7"
        )
        elements_desc.pack(pady=(0, 20))
        
        elements_button = ctk.CTkButton(
            elements_card,
            text="Play Elements Mode",
            font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
            fg_color="#3498DB",
            hover_color="#2980B9",
            corner_radius=10,
            height=50,
            command=lambda: self.start_game("elements")
        )
        elements_button.pack(pady=(0, 30))
        
        # Countries mode card
        countries_card = ctk.CTkFrame(
            mode_frame,
            fg_color="#2C3E50",
            corner_radius=15,
            height=250
        )
        countries_card.pack(fill="x", padx=30, pady=(15, 30))
        
        countries_title = ctk.CTkLabel(
            countries_card,
            text="🌍 COUNTRY MODE",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#E74C3C"
        )
        countries_title.pack(pady=(20, 10))
        
        countries_desc = ctk.CTkLabel(
            countries_card,
            text="Guess countries from clues by typing your answer",
            font=ctk.CTkFont(family="Arial", size=16),
            text_color="#BDC3C7"
        )
        countries_desc.pack(pady=(0, 20))
        
        countries_button = ctk.CTkButton(
            countries_card,
            text="Play Countries Mode",
            font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            corner_radius=10,
            height=50,
            command=lambda: self.start_game("countries")
        )
        countries_button.pack(pady=(0, 30))
    
    def start_game(self, mode):
        """Initialize and start the selected game mode"""
        self.current_mode = mode
        self.current_question = 0
        self.score = 0
        self.wrong_answers = 0
        self.skipped_questions = 0
        self.game_results = []
        
        if mode == "elements":
            self.show_elements_question()
        else:
            self.show_countries_question()
    
    def show_elements_question(self):
        """Display a periodic table question with multiple choice"""
        self.clear_screen()
        
        if self.current_question >= 10:  # End game after 10 questions
            self.show_results()
            return
        
        # Select random element
        self.current_element = random.choice(self.elements_data)
        
        # Select 3 random clues
        self.selected_clues = random.sample(self.current_element["clues"], 3)
        
        # Create question frame
        question_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=20
        )
        question_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Question header
        header_frame = ctk.CTkFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        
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
        
        # Clues section
        clues_frame = ctk.CTkFrame(
            question_frame,
            fg_color="#34495E",
            corner_radius=15
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        clues_title = ctk.CTkLabel(
            clues_frame,
            text="🔍 Clues",
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#3498DB"
        )
        clues_title.pack(pady=(20, 15))
        
        for clue in self.selected_clues:
            clue_label = ctk.CTkLabel(
                clues_frame,
                text=f"• {clue}",
                font=ctk.CTkFont(family="Arial", size=14),
                text_color="#ECF0F1",
                wraplength=800,
                justify="left"
            )
            clue_label.pack(pady=(0, 10), padx=20)
        
        # Answer options frame
        options_frame = ctk.CTkFrame(question_frame, fg_color="transparent")
        options_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        question_label = ctk.CTkLabel(
            options_frame,
            text="Which element am I?",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color="#F39C12"
        )
        question_label.pack(pady=(0, 20))
        
        # Generate wrong answers
        wrong_elements = [elem for elem in self.elements_data if elem != self.current_element]
        wrong_answers = random.sample(wrong_elements, 2)
        
        # Create answer buttons
        all_answers = [self.current_element] + wrong_answers
        random.shuffle(all_answers)
        
        self.answer_buttons = []
        for i, answer in enumerate(all_answers):
            btn = ctk.CTkButton(
                options_frame,
                text=answer["name"],
                font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
                fg_color="#3498DB",
                hover_color="#2980B9",
                corner_radius=10,
                height=50,
                command=lambda ans=answer: self.check_element_answer(ans)
            )
            btn.pack(fill="x", pady=(0, 15), padx=50)
            self.answer_buttons.append(btn)
        
        # Skip button
        skip_frame = ctk.CTkFrame(question_frame, fg_color="transparent")
        skip_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        skip_button = ctk.CTkButton(
            skip_frame,
            text="Skip Question ⏭️",
            font=ctk.CTkFont(family="Arial", size=14),
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            corner_radius=10,
            height=40,
            command=self.skip_question
        )
        skip_button.pack()
    
    def show_countries_question(self):
        """Display a country question with text input"""
        self.clear_screen()
        
        if self.current_question >= 10:  # End game after 10 questions
            self.show_results()
            return
        
        # Select random country
        self.current_country = random.choice(self.countries_data)
        
        # Select 3 random clues
        self.selected_clues = random.sample(self.current_country["clues"], 3)
        
        # Create question frame
        question_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=20
        )
        question_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Question header
        header_frame = ctk.CTkFrame(question_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        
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
        
        # Clues section
        clues_frame = ctk.CTkFrame(
            question_frame,
            fg_color="#2C3E50",
            corner_radius=15
        )
        clues_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        clues_title = ctk.CTkLabel(
            clues_frame,
            text="🌍 Clues",
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#E74C3C"
        )
        clues_title.pack(pady=(20, 15))
        
        for clue in self.selected_clues:
            clue_label = ctk.CTkLabel(
                clues_frame,
                text=f"• {clue}",
                font=ctk.CTkFont(family="Arial", size=14),
                text_color="#ECF0F1",
                wraplength=800,
                justify="left"
            )
            clue_label.pack(pady=(0, 10), padx=20)
        
        # Input section
        input_frame = ctk.CTkFrame(question_frame, fg_color="transparent")
        input_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        question_label = ctk.CTkLabel(
            input_frame,
            text="Which country am I?",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color="#F39C12"
        )
        question_label.pack(pady=(0, 20))
        
        # Answer entry
        self.answer_entry = ctk.CTkEntry(
            input_frame,
            font=ctk.CTkFont(family="Arial", size=16),
            placeholder_text="Type your answer here...",
            corner_radius=10,
            height=50
        )
        self.answer_entry.pack(fill="x", padx=50, pady=(0, 20))
        self.answer_entry.bind("<Return>", lambda e: self.check_country_answer())
        
        # Submit and skip buttons
        button_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=50)
        
        submit_button = ctk.CTkButton(
            button_frame,
            text="Submit Answer ✅",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#27AE60",
            hover_color="#229954",
            corner_radius=10,
            height=45,
            command=self.check_country_answer
        )
        submit_button.pack(side="left", expand=True, padx=(0, 10))
        
        skip_button = ctk.CTkButton(
            button_frame,
            text="Skip Question ⏭️",
            font=ctk.CTkFont(family="Arial", size=16),
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            corner_radius=10,
            height=45,
            command=self.skip_question
        )
        skip_button.pack(side="right", expand=True, padx=(10, 0))
    
    def check_element_answer(self, selected_answer):
        """Check if the selected element answer is correct"""
        is_correct = selected_answer == self.current_element
        
        if is_correct:
            self.score += 1
            self.show_feedback(True, "Correct! 🎉")
        else:
            self.wrong_answers += 1
            self.show_feedback(False, f"Wrong! The correct answer was {self.current_element['name']}")
        
        # Record result
        self.game_results.append({
            "question": self.current_question + 1,
            "user_answer": selected_answer["name"],
            "correct_answer": self.current_element["name"],
            "result": "Correct" if is_correct else "Wrong",
            "clues": self.selected_clues
        })
        
        # Move to next question after delay
        self.root.after(2000, self.next_question)
    
    def check_country_answer(self):
        """Check if the typed country answer is correct"""
        user_answer = self.answer_entry.get().strip()
        
        if not user_answer:
            return
        
        is_correct = user_answer.lower() == self.current_country["name"].lower()
        
        if is_correct:
            self.score += 1
            self.show_feedback(True, "Correct! 🎉")
        else:
            self.wrong_answers += 1
            self.show_feedback(False, f"Wrong! The correct answer was {self.current_country['name']}")
        
        # Record result
        self.game_results.append({
            "question": self.current_question + 1,
            "user_answer": user_answer,
            "correct_answer": self.current_country["name"],
            "result": "Correct" if is_correct else "Wrong",
            "clues": self.selected_clues
        })
        
        # Move to next question after delay
        self.root.after(2000, self.next_question)
    
    def skip_question(self):
        """Skip the current question"""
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
        
        self.show_feedback(None, "Question skipped")
        self.root.after(1500, self.next_question)
    
    def show_feedback(self, is_correct, message):
        """Show feedback for the answer"""
        # Disable all answer buttons
        if hasattr(self, 'answer_buttons'):
            for btn in self.answer_buttons:
                btn.configure(state="disabled")
        
        # Create feedback popup
        feedback_frame = ctk.CTkFrame(
            self.root,
            fg_color="#2B2B2B",
            corner_radius=15
        )
        feedback_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Choose color based on result
        if is_correct is True:
            color = "#27AE60"
            bg_color = "#145A32"
        elif is_correct is False:
            color = "#E74C3C"
            bg_color = "#641E16"
        else:  # Skipped
            color = "#95A5A6"
            bg_color = "#424949"
        
        feedback_label = ctk.CTkLabel(
            feedback_frame,
            text=message,
            font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
            text_color=color
        )
        feedback_label.pack(padx=40, pady=20)
        
        # Auto-remove feedback after delay
        self.root.after(2000, feedback_frame.destroy)
    
    def next_question(self):
        """Move to the next question"""
        self.current_question += 1
        
        if self.current_mode == "elements":
            self.show_elements_question()
        else:
            self.show_countries_question()
    
    def show_results(self):
        """Display the game results screen"""
        self.clear_screen()
        
        # Results frame
        results_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="#2B2B2B",
            corner_radius=20
        )
        results_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Results header
        header_frame = ctk.CTkFrame(results_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(30, 20))
        
        results_title = ctk.CTkLabel(
            header_frame,
            text="🎊 GAME COMPLETED! 🎊",
            font=ctk.CTkFont(family="Arial", size=32, weight="bold"),
            text_color="#F39C12"
        )
        results_title.pack()
        
        # Score summary
        summary_frame = ctk.CTkFrame(
            results_frame,
            fg_color="#34495E",
            corner_radius=15
        )
        summary_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        # Calculate percentages
        total_questions = self.score + self.wrong_answers + self.skipped_questions
        correct_pct = (self.score / total_questions * 100) if total_questions > 0 else 0
        
        summary_label = ctk.CTkLabel(
            summary_frame,
            text=f"Final Score: {self.score}/{total_questions} ({correct_pct:.1f}%)",
            font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
            text_color="#27AE60"
        )
        summary_label.pack(pady=(20, 10))
        
        # Detailed stats
        stats_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Correct answers
        correct_frame = ctk.CTkFrame(stats_frame, fg_color="#27AE60", corner_radius=10)
        correct_frame.pack(side="left", expand=True, padx=5, pady=5)
        ctk.CTkLabel(
            correct_frame,
            text=f"✅ Correct\n{self.score}",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color="white"
        ).pack(pady=10)
        
        # Wrong answers
        wrong_frame = ctk.CTkFrame(stats_frame, fg_color="#E74C3C", corner_radius=10)
        wrong_frame.pack(side="left", expand=True, padx=5, pady=5)
        ctk.CTkLabel(
            wrong_frame,
            text=f"❌ Wrong\n{self.wrong_answers}",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color="white"
        ).pack(pady=10)
        
        # Skipped questions
        skipped_frame = ctk.CTkFrame(stats_frame, fg_color="#95A5A6", corner_radius=10)
        skipped_frame.pack(side="left", expand=True, padx=5, pady=5)
        ctk.CTkLabel(
            skipped_frame,
            text=f"⏭️ Skipped\n{self.skipped_questions}",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color="white"
        ).pack(pady=10)
        
        # Detailed results table
        table_frame = ctk.CTkFrame(
            results_frame,
            fg_color="#2C3E50",
            corner_radius=15
        )
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        # Table header
        header_labels = ["Q#", "Your Answer", "Correct Answer", "Result"]
        for i, header in enumerate(header_labels):
            label = ctk.CTkLabel(
                table_frame,
                text=header,
                font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                text_color="#F39C12"
            )
            label.grid(row=0, column=i, padx=10, pady=10, sticky="ew")
        
        # Table data
        for i, result in enumerate(self.game_results):
            row = i + 1
            
            # Question number
            q_num = ctk.CTkLabel(
                table_frame,
                text=str(result["question"]),
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#ECF0F1"
            )
            q_num.grid(row=row, column=0, padx=10, pady=5, sticky="ew")
            
            # User answer
            user_ans = ctk.CTkLabel(
                table_frame,
                text=result["user_answer"],
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#ECF0F1",
                wraplength=200
            )
            user_ans.grid(row=row, column=1, padx=10, pady=5, sticky="ew")
            
            # Correct answer
            correct_ans = ctk.CTkLabel(
                table_frame,
                text=result["correct_answer"],
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#ECF0F1",
                wraplength=200
            )
            correct_ans.grid(row=row, column=2, padx=10, pady=5, sticky="ew")
            
            # Result with color
            result_colors = {
                "Correct": "#27AE60",
                "Wrong": "#E74C3C", 
                "Skipped": "#95A5A6"
            }
            result_label = ctk.CTkLabel(
                table_frame,
                text=result["result"],
                font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                text_color=result_colors.get(result["result"], "#ECF0F1")
            )
            result_label.grid(row=row, column=3, padx=10, pady=5, sticky="ew")
        
        # Configure grid weights
        for i in range(4):
            table_frame.grid_columnconfigure(i, weight=1)
        
        # Action buttons
        button_frame = ctk.CTkFrame(results_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        restart_button = ctk.CTkButton(
            button_frame,
            text="🔄 Play Again",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#3498DB",
            hover_color="#2980B9",
            corner_radius=10,
            height=50,
            command=self.show_title_screen
        )
        restart_button.pack(side="left", expand=True, padx=(0, 10))
        
        exit_button = ctk.CTkButton(
            button_frame,
            text="❌ Exit Game",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            fg_color="#E74C3C",
            hover_color="#C0392B",
            corner_radius=10,
            height=50,
            command=self.root.quit
        )
        exit_button.pack(side="right", expand=True, padx=(10, 0))
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

if __name__ == "__main__":
    game = GuessingGame()
    game.run()