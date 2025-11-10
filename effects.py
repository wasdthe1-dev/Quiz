"""
Visual effects and animations for the Premium Guessing Game
"""

import customtkinter as ctk
import math
import random
import time
from typing import List, Tuple, Callable

class FloatingAnimation:
    """Creates floating animation effect for widgets"""
    def __init__(self, widget, amplitude=10, speed=0.05):
        self.widget = widget
        self.amplitude = amplitude
        self.speed = speed
        self.base_y = widget.winfo_y()
        self.time = 0
        self.active = False
        self.animate()
    
    def animate(self):
        if self.active:
            self.time += self.speed
            offset = math.sin(self.time) * self.amplitude
            try:
                self.widget.place(y=self.base_y + offset)
            except:
                pass
            self.widget.after(50, self.animate)
    
    def start(self):
        self.active = True
        self.animate()
    
    def stop(self):
        self.active = False

class PulseAnimation:
    """Creates pulsing animation effect"""
    def __init__(self, widget, min_scale=0.95, max_scale=1.05, speed=0.1):
        self.widget = widget
        self.min_scale = min_scale
        self.max_scale = max_scale
        self.speed = speed
        self.time = 0
        self.active = False
        self.original_font = widget.cget("font")
        self.animate()
    
    def animate(self):
        if self.active:
            self.time += self.speed
            scale = self.min_scale + (math.sin(self.time) + 1) / 2 * (self.max_scale - self.min_scale)
            
            if hasattr(self.widget, 'configure'):
                try:
                    if isinstance(self.original_font, tuple):
                        font_size = int(self.original_font[1] * scale)
                        self.widget.configure(font=(self.original_font[0], font_size))
                except:
                    pass
            
            self.widget.after(50, self.animate)
    
    def start(self):
        self.active = True
        self.animate()
    
    def stop(self):
        self.active = False
        if hasattr(self.widget, 'configure'):
            try:
                self.widget.configure(font=self.original_font)
            except:
                pass

class GradientBackground:
    """Creates animated gradient background"""
    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.colors = [
            "#1a1a2e", "#16213e", "#0f3460", "#533483", "#e94560"
        ]
        self.color_index = 0
        self.active = False
        self.create_gradient()
    
    def create_gradient(self):
        """Create gradient background"""
        self.canvas.delete("gradient")
        
        # Create gradient rectangles
        for i in range(len(self.colors) - 1):
            start_color = self.colors[i]
            end_color = self.colors[i + 1]
            
            y1 = (i / len(self.colors)) * self.height
            y2 = ((i + 1) / len(self.colors)) * self.height
            
            # Create gradient by drawing multiple rectangles with interpolated colors
            steps = 20
            for j in range(steps):
                ratio = j / steps
                
                # Interpolate colors
                r1, g1, b1 = self.hex_to_rgb(start_color)
                r2, g2, b2 = self.hex_to_rgb(end_color)
                
                r = int(r1 + (r2 - r1) * ratio)
                g = int(g1 + (g2 - g1) * ratio)
                b = int(b1 + (b2 - b1) * ratio)
                
                color = f"#{r:02x}{g:02x}{b:02x}"
                
                rect_y1 = y1 + (y2 - y1) * (j / steps)
                rect_y2 = y1 + (y2 - y1) * ((j + 1) / steps)
                
                self.canvas.create_rectangle(
                    0, rect_y1, self.width, rect_y2,
                    fill=color, outline="", tags="gradient"
                )
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def animate_colors(self):
        """Animate gradient colors"""
        if self.active:
            self.color_index = (self.color_index + 1) % len(self.colors)
            self.colors = self.colors[1:] + [self.colors[0]]
            self.create_gradient()
            self.canvas.after(2000, self.animate_colors)
    
    def start(self):
        self.active = True
        self.animate_colors()
    
    def stop(self):
        self.active = False

class NeonGlowEffect:
    """Creates neon glow effect for text"""
    def __init__(self, canvas, x, y, text, color="#00ff00", size=24):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.text = text
        self.base_color = color
        self.size = size
        self.glow_items = []
        self.active = False
        self.intensity = 0
        self.create_glow()
    
    def create_glow(self):
        """Create neon glow effect"""
        # Clear existing glow
        for item in self.glow_items:
            self.canvas.delete(item)
        self.glow_items = []
        
        # Create multiple layers for glow effect
        intensities = [0.3, 0.6, 1.0]
        sizes = [self.size + 8, self.size + 4, self.size]
        
        for i, (intensity, size) in enumerate(intensities):
            alpha = int(255 * intensity * (0.5 + 0.5 * math.sin(self.intensity)))
            color = self.adjust_alpha(self.base_color, alpha)
            
            item = self.canvas.create_text(
                self.x, self.y, text=self.text,
                fill=color, font=("Arial", size, "bold")
            )
            self.glow_items.append(item)
    
    def adjust_alpha(self, color, alpha):
        """Adjust color alpha"""
        # This is a simplified implementation
        # In a real implementation, you'd handle RGBA colors
        return color
    
    def animate(self):
        """Animate glow intensity"""
        if self.active:
            self.intensity += 0.1
            self.create_glow()
            self.canvas.after(100, self.animate)
    
    def start(self):
        self.active = True
        self.animate()
    
    def stop(self):
        self.active = False

class TypewriterEffect:
    """Creates typewriter animation for text"""
    def __init__(self, widget, text, speed=100, callback=None):
        self.widget = widget
        self.full_text = text
        self.speed = speed
        self.callback = callback
        self.current_index = 0
        self.start()
    
    def start(self):
        """Start typewriter effect"""
        if self.current_index <= len(self.full_text):
            self.widget.configure(text=self.full_text[:self.current_index])
            self.current_index += 1
            self.widget.after(self.speed, self.start)
        elif self.callback:
            self.callback()

class SlideInTransition:
    """Creates slide-in transition effect"""
    def __init__(self, widget, direction="right", duration=500, callback=None):
        self.widget = widget
        self.direction = direction
        self.duration = duration
        self.callback = callback
        self.start_animation()
    
    def start_animation(self):
        """Start slide-in animation"""
        # Get original position
        if hasattr(self.widget, 'place_info'):
            info = self.widget.place_info()
            self.original_x = int(info.get('x', 0))
            self.original_y = int(info.get('y', 0))
        else:
            self.original_x = self.widget.winfo_x()
            self.original_y = self.widget.winfo_y()
        
        # Calculate start position based on direction
        parent_width = self.widget.master.winfo_width()
        parent_height = self.widget.master.winfo_height()
        
        if self.direction == "right":
            start_x = parent_width
            start_y = self.original_y
        elif self.direction == "left":
            start_x = -self.widget.winfo_width()
            start_y = self.original_y
        elif self.direction == "up":
            start_x = self.original_x
            start_y = -self.widget.winfo_height()
        elif self.direction == "down":
            start_x = self.original_x
            start_y = parent_height
        
        # Set initial position
        self.widget.place(x=start_x, y=start_y)
        
        # Animate to original position
        self.animate_slide(start_x, start_y, self.original_x, self.original_y)
    
    def animate_slide(self, current_x, current_y, target_x, target_y):
        """Animate sliding motion"""
        steps = 30
        step_duration = self.duration // steps
        
        def animate_step(step=0):
            if step <= steps:
                progress = step / steps
                
                new_x = current_x + (target_x - current_x) * progress
                new_y = current_y + (target_y - current_y) * progress
                
                self.widget.place(x=new_x, y=new_y)
                
                self.widget.after(step_duration, animate_step, step + 1)
            elif self.callback:
                self.callback()
        
        animate_step()

class RippleEffect:
    """Creates ripple effect on button click"""
    def __init__(self, widget, x, y, color="#3498DB", max_radius=50):
        self.widget = widget
        self.x = x
        self.y = y
        self.color = color
        self.max_radius = max_radius
        self.current_radius = 0
        self.canvas = None
        self.create_ripple()
    
    def create_ripple(self):
        """Create ripple animation"""
        # Create canvas for ripple effect
        self.canvas = ctk.CTkCanvas(
            self.widget,
            width=self.widget.winfo_width(),
            height=self.widget.winfo_height(),
            highlightthickness=0,
            bg=''
        )
        self.canvas.place(x=0, y=0)
        
        self.animate_ripple()
    
    def animate_ripple(self):
        """Animate ripple expansion"""
        if self.current_radius < self.max_radius:
            self.canvas.delete("ripple")
            
            # Draw expanding circle
            alpha = max(0, 1 - self.current_radius / self.max_radius)
            color = self.adjust_alpha(self.color, alpha * 255)
            
            self.canvas.create_oval(
                self.x - self.current_radius,
                self.y - self.current_radius,
                self.x + self.current_radius,
                self.y + self.current_radius,
                outline=color,
                width=2,
                tags="ripple"
            )
            
            self.current_radius += 3
            self.widget.after(30, self.animate_ripple)
        else:
            self.canvas.destroy()
    
    def adjust_alpha(self, color, alpha):
        """Adjust color alpha"""
        # Simplified implementation
        return color

class ConfettiEffect:
    """Creates confetti animation for celebrations"""
    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.confetti_pieces = []
        self.colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
        self.active = False
    
    def create_confetti(self, count=50):
        """Create confetti pieces"""
        for _ in range(count):
            piece = {
                'id': self.canvas.create_oval(
                    random.randint(0, self.width),
                    -10,
                    random.randint(0, self.width) + 10,
                    0,
                    fill=random.choice(self.colors),
                    outline=""
                ),
                'x': random.randint(0, self.width),
                'y': -10,
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(2, 5),
                'rotation': 0,
                'rotation_speed': random.uniform(-5, 5)
            }
            self.confetti_pieces.append(piece)
    
    def animate(self):
        """Animate confetti falling"""
        if self.active and self.confetti_pieces:
            for piece in self.confetti_pieces[:]:
                # Update position
                piece['x'] += piece['vx']
                piece['y'] += piece['vy']
                piece['rotation'] += piece['rotation_speed']
                
                # Apply gravity
                piece['vy'] += 0.1
                
                # Update canvas
                self.canvas.coords(
                    piece['id'],
                    piece['x'], piece['y'],
                    piece['x'] + 10, piece['y'] + 10
                )
                
                # Remove pieces that are off screen
                if piece['y'] > self.height + 50:
                    self.canvas.delete(piece['id'])
                    self.confetti_pieces.remove(piece)
            
            if self.confetti_pieces:
                self.canvas.after(30, self.animate)
            else:
                self.active = False
    
    def start(self):
        """Start confetti animation"""
        if not self.active:
            self.active = True
            self.create_confetti()
            self.animate()
    
    def stop(self):
        """Stop confetti animation"""
        self.active = False
        for piece in self.confetti_pieces:
            self.canvas.delete(piece['id'])
        self.confetti_pieces = []

# Utility functions for animations
def ease_in_out_cubic(t):
    """Ease in-out cubic function"""
    if t < 0.5:
        return 4 * t * t * t
    else:
        return 1 - pow(-2 * t + 2, 3) / 2

def ease_out_bounce(t):
    """Ease out bounce function"""
    n1 = 7.5625
    d1 = 2.75
    
    if t < 1 / d1:
        return n1 * t * t
    elif t < 2 / d1:
        return n1 * (t -= 1.5 / d1) * t + 0.75
    elif t < 2.5 / d1:
        return n1 * (t -= 2.25 / d1) * t + 0.9375
    else:
        return n1 * (t -= 2.625 / d1) * t + 0.984375

def interpolate_color(color1, color2, factor):
    """Interpolate between two colors"""
    # Convert hex to RGB
    def hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    # Convert RGB to hex
    def rgb_to_hex(rgb):
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
    
    rgb1 = hex_to_rgb(color1)
    rgb2 = hex_to_rgb(color2)
    
    interpolated = tuple(int(rgb1[i] + (rgb2[i] - rgb1[i]) * factor) for i in range(3))
    return rgb_to_hex(interpolated)