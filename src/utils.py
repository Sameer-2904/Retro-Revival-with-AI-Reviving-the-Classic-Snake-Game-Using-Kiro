"""
Utility Module for Retro Revival Snake Game
Contains constants, enums, and helper functions for retro-style gameplay.
"""

from enum import Enum

class Direction(Enum):
    """Snake movement directions."""
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4

class Colors:
    """Retro color palette inspired by classic arcade games."""
    # Primary colors
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    
    # Snake colors
    GREEN = (0, 255, 0)
    BRIGHT_GREEN = (50, 255, 50)
    
    # Game element colors
    RED = (255, 0, 0)
    YELLOW = (255, 255, 0)
    CYAN = (0, 255, 255)
    MAGENTA = (255, 0, 255)
    
    # UI colors
    GRAY = (128, 128, 128)
    DARK_GRAY = (64, 64, 64)
    LIGHT_GRAY = (192, 192, 192)
    
    # Retro accent colors
    ORANGE = (255, 165, 0)
    PURPLE = (128, 0, 128)
    LIME = (50, 205, 50)

class GameConfig:
    """Game configuration constants for retro feel."""
    # Display settings (classic 4:3 aspect ratio)
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 600
    
    # Grid settings (evenly divisible for pixel-perfect rendering)
    CELL_SIZE = 20
    GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE  # 40 cells
    GRID_HEIGHT = WINDOW_HEIGHT // CELL_SIZE  # 30 cells
    
    # Game timing
    FPS = 60  # Smooth 60fps for modern feel
    BASE_SPEED = 200  # Base milliseconds between moves (adjustable by AI)
    
    # Gameplay constants
    INITIAL_SNAKE_LENGTH = 3
    POINTS_PER_FOOD = 10
    
    # AI tuning
    MAX_OBSTACLES = 8
    DIFFICULTY_SCALING_FACTOR = 1.2
    SAFETY_LOOKAHEAD_STEPS = 3

class GameStats:
    """Helper class for tracking game statistics."""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset all statistics."""
        self.games_played = 0
        self.total_score = 0
        self.high_score = 0
        self.total_time_played = 0
        self.average_survival_time = 0
        self.food_eaten_total = 0
        
    def update_game_stats(self, score: int, survival_time: int, food_eaten: int):
        """Update statistics after a game ends."""
        self.games_played += 1
        self.total_score += score
        self.high_score = max(self.high_score, score)
        self.total_time_played += survival_time
        self.food_eaten_total += food_eaten
        
        if self.games_played > 0:
            self.average_survival_time = self.total_time_played / self.games_played
    
    def get_average_score(self) -> float:
        """Calculate average score across all games."""
        return self.total_score / max(1, self.games_played)
    
    def get_performance_rating(self) -> str:
        """Get qualitative performance rating."""
        avg_score = self.get_average_score()
        
        if avg_score >= 500:
            return "Expert"
        elif avg_score >= 300:
            return "Advanced"
        elif avg_score >= 150:
            return "Intermediate"
        elif avg_score >= 50:
            return "Beginner"
        else:
            return "Novice"

def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max."""
    return max(min_val, min(max_val, value))

def manhattan_distance(pos1: tuple, pos2: tuple) -> int:
    """Calculate Manhattan distance between two positions."""
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

def is_valid_position(x: int, y: int) -> bool:
    """Check if position is within game grid bounds."""
    return 0 <= x < GameConfig.GRID_WIDTH and 0 <= y < GameConfig.GRID_HEIGHT

def get_adjacent_positions(pos: tuple) -> list:
    """Get all adjacent positions (up, down, left, right)."""
    x, y = pos
    adjacent = []
    
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        new_x, new_y = x + dx, y + dy
        if is_valid_position(new_x, new_y):
            adjacent.append((new_x, new_y))
    
    return adjacent

def calculate_score_multiplier(consecutive_food: int, speed_level: float) -> float:
    """Calculate score multiplier based on performance."""
    base_multiplier = 1.0
    
    # Bonus for consecutive food without dying
    if consecutive_food > 5:
        base_multiplier += (consecutive_food - 5) * 0.1
    
    # Bonus for higher speed
    base_multiplier += (speed_level - 1.0) * 0.2
    
    return clamp(base_multiplier, 1.0, 3.0)

def format_time(milliseconds: int) -> str:
    """Format time in milliseconds to MM:SS format."""
    seconds = milliseconds // 1000
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{minutes:02d}:{seconds:02d}"

def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation between start and end values."""
    return start + (end - start) * clamp(t, 0.0, 1.0)

class RetroEffects:
    """Helper class for retro visual effects."""
    
    @staticmethod
    def get_pulse_alpha(time_ms: int, period: int = 1000) -> int:
        """Get pulsing alpha value for retro effects."""
        import math
        phase = (time_ms % period) / period * 2 * math.pi
        return int(128 + 127 * math.sin(phase))
    
    @staticmethod
    def get_rainbow_color(time_ms: int, period: int = 2000) -> tuple:
        """Get cycling rainbow color for retro effects."""
        import math
        phase = (time_ms % period) / period * 2 * math.pi
        
        r = int(128 + 127 * math.sin(phase))
        g = int(128 + 127 * math.sin(phase + 2 * math.pi / 3))
        b = int(128 + 127 * math.sin(phase + 4 * math.pi / 3))
        
        return (r, g, b)
    
    @staticmethod
    def apply_scanlines(surface, line_spacing: int = 2):
        """Apply retro scanline effect to surface."""
        import pygame
        width, height = surface.get_size()
        
        for y in range(0, height, line_spacing):
            pygame.draw.line(surface, (0, 0, 0, 64), (0, y), (width, y))

# Retro sound effect helpers (for future audio implementation)
class SoundEffects:
    """Constants for retro sound effects."""
    
    # Sound file names (to be implemented)
    FOOD_EAT = "eat.wav"
    GAME_OVER = "game_over.wav"
    DIRECTION_CHANGE = "turn.wav"
    OBSTACLE_HIT = "hit.wav"
    LEVEL_UP = "level_up.wav"
    
    # Sound frequencies for procedural generation
    FREQ_FOOD = 440  # A4 note
    FREQ_DEATH = 220  # A3 note
    FREQ_TURN = 330  # E4 note