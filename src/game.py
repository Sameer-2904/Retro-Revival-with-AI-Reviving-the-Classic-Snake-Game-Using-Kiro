"""
Retro Revival AI Snake Game - Main Game Module
Classic Snake game with modern AI enhancements for adaptive gameplay.
"""

import pygame
import random
import sys
from enum import Enum
from typing import List, Tuple, Optional
from ai_logic import AIController
from utils import Colors, GameConfig, Direction

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    GAME_OVER = 3
    PAUSED = 4

class SnakeGame:
    def __init__(self):
        """Initialize the retro Snake game with AI enhancements."""
        pygame.init()
        
        # Display setup with retro resolution
        self.screen = pygame.display.set_mode((GameConfig.WINDOW_WIDTH, GameConfig.WINDOW_HEIGHT))
        pygame.display.set_caption("Retro Revival AI Snake")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.state = GameState.MENU
        self.reset_game()
        
        # AI Controller for intelligent features
        self.ai_controller = AIController()
        
        # Retro font for authentic feel
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
    def reset_game(self):
        """Reset game to initial state."""
        # Snake starts in center, moving right
        center_x = GameConfig.GRID_WIDTH // 2
        center_y = GameConfig.GRID_HEIGHT // 2
        self.snake = [(center_x, center_y), (center_x - 1, center_y), (center_x - 2, center_y)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        
        # Game metrics
        self.score = 0
        self.food_eaten = 0
        self.game_start_time = pygame.time.get_ticks()
        self.last_move_time = 0
        
        # Generate initial food and obstacles
        self.food = self.generate_food()
        self.obstacles = []
        
        # AI state
        self.ai_suggestions_enabled = True
        self.suggested_direction = None
        
    def generate_food(self) -> Tuple[int, int]:
        """Generate food at random empty position."""
        while True:
            x = random.randint(0, GameConfig.GRID_WIDTH - 1)
            y = random.randint(0, GameConfig.GRID_HEIGHT - 1)
            if (x, y) not in self.snake and (x, y) not in self.obstacles:
                return (x, y)
    
    def handle_input(self):
        """Handle player input with retro-style controls."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                        self.reset_game()
                        
                elif self.state == GameState.PLAYING:
                    # Classic WASD/Arrow controls
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        if self.direction != Direction.DOWN:
                            self.next_direction = Direction.UP
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        if self.direction != Direction.UP:
                            self.next_direction = Direction.DOWN
                    elif event.key in [pygame.K_LEFT, pygame.K_a]:
                        if self.direction != Direction.RIGHT:
                            self.next_direction = Direction.LEFT
                    elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                        if self.direction != Direction.LEFT:
                            self.next_direction = Direction.RIGHT
                    elif event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                        
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.MENU
                        
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.PLAYING
        
        return True
    
    def update_game(self):
        """Update game logic with AI enhancements."""
        if self.state != GameState.PLAYING:
            return
            
        current_time = pygame.time.get_ticks()
        
        # AI-adjusted game speed based on performance
        move_delay = self.ai_controller.get_adaptive_speed(
            self.score, 
            current_time - self.game_start_time,
            self.food_eaten
        )
        
        if current_time - self.last_move_time < move_delay:
            return
            
        self.last_move_time = current_time
        
        # Update direction
        self.direction = self.next_direction
        
        # Get AI suggestion for safe movement
        if self.ai_suggestions_enabled:
            self.suggested_direction = self.ai_controller.suggest_safe_direction(
                self.snake, self.direction, self.obstacles
            )
        
        # Move snake
        head_x, head_y = self.snake[0]
        
        if self.direction == Direction.UP:
            new_head = (head_x, head_y - 1)
        elif self.direction == Direction.DOWN:
            new_head = (head_x, head_y + 1)
        elif self.direction == Direction.LEFT:
            new_head = (head_x - 1, head_y)
        elif self.direction == Direction.RIGHT:
            new_head = (head_x + 1, head_y)
        
        # Check collisions
        if self.check_collision(new_head):
            self.state = GameState.GAME_OVER
            return
            
        self.snake.insert(0, new_head)
        
        # Check food consumption
        if new_head == self.food:
            self.score += 10
            self.food_eaten += 1
            self.food = self.generate_food()
            
            # AI generates adaptive obstacles
            if self.ai_controller.should_add_obstacle(self.score, len(self.obstacles)):
                new_obstacle = self.ai_controller.generate_smart_obstacle(
                    self.snake, self.food, self.obstacles
                )
                if new_obstacle:
                    self.obstacles.append(new_obstacle)
        else:
            # Remove tail if no food eaten
            self.snake.pop()
    
    def check_collision(self, pos: Tuple[int, int]) -> bool:
        """Check if position collides with walls, snake, or obstacles."""
        x, y = pos
        
        # Wall collision
        if x < 0 or x >= GameConfig.GRID_WIDTH or y < 0 or y >= GameConfig.GRID_HEIGHT:
            return True
            
        # Snake collision
        if pos in self.snake:
            return True
            
        # Obstacle collision
        if pos in self.obstacles:
            return True
            
        return False
    
    def draw_game(self):
        """Render game with retro pixel-perfect graphics."""
        self.screen.fill(Colors.BLACK)
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_gameplay()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.state == GameState.PAUSED:
            self.draw_gameplay()
            self.draw_pause_overlay()
            
        pygame.display.flip()
    
    def draw_menu(self):
        """Draw retro-style main menu."""
        title = self.font_large.render("RETRO SNAKE AI", True, Colors.GREEN)
        subtitle = self.font_medium.render("Press SPACE to Start", True, Colors.WHITE)
        ai_info = self.font_small.render("Enhanced with AI Intelligence", True, Colors.CYAN)
        
        title_rect = title.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 200))
        subtitle_rect = subtitle.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 300))
        ai_rect = ai_info.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 350))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)
        self.screen.blit(ai_info, ai_rect)
    
    def draw_gameplay(self):
        """Draw main gameplay with retro grid aesthetics."""
        # Draw grid background
        for x in range(0, GameConfig.WINDOW_WIDTH, GameConfig.CELL_SIZE):
            pygame.draw.line(self.screen, Colors.DARK_GRAY, (x, 0), (x, GameConfig.WINDOW_HEIGHT))
        for y in range(0, GameConfig.WINDOW_HEIGHT, GameConfig.CELL_SIZE):
            pygame.draw.line(self.screen, Colors.DARK_GRAY, (0, y), (GameConfig.WINDOW_WIDTH, y))
        
        # Draw snake with retro styling
        for i, segment in enumerate(self.snake):
            x, y = segment
            rect = pygame.Rect(x * GameConfig.CELL_SIZE, y * GameConfig.CELL_SIZE, 
                             GameConfig.CELL_SIZE, GameConfig.CELL_SIZE)
            
            # Head is brighter green
            color = Colors.BRIGHT_GREEN if i == 0 else Colors.GREEN
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, Colors.WHITE, rect, 1)
        
        # Draw food with pulsing effect
        food_x, food_y = self.food
        food_rect = pygame.Rect(food_x * GameConfig.CELL_SIZE, food_y * GameConfig.CELL_SIZE,
                               GameConfig.CELL_SIZE, GameConfig.CELL_SIZE)
        pygame.draw.rect(self.screen, Colors.RED, food_rect)
        pygame.draw.rect(self.screen, Colors.WHITE, food_rect, 2)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            obs_x, obs_y = obstacle
            obs_rect = pygame.Rect(obs_x * GameConfig.CELL_SIZE, obs_y * GameConfig.CELL_SIZE,
                                  GameConfig.CELL_SIZE, GameConfig.CELL_SIZE)
            pygame.draw.rect(self.screen, Colors.GRAY, obs_rect)
            pygame.draw.rect(self.screen, Colors.WHITE, obs_rect, 1)
        
        # Draw AI suggestion indicator
        if self.suggested_direction and self.ai_suggestions_enabled:
            self.draw_ai_suggestion()
        
        # Draw HUD
        self.draw_hud()
    
    def draw_ai_suggestion(self):
        """Draw AI movement suggestion indicator."""
        head_x, head_y = self.snake[0]
        
        # Calculate suggestion position
        if self.suggested_direction == Direction.UP:
            suggest_pos = (head_x, head_y - 1)
        elif self.suggested_direction == Direction.DOWN:
            suggest_pos = (head_x, head_y + 1)
        elif self.suggested_direction == Direction.LEFT:
            suggest_pos = (head_x - 1, head_y)
        elif self.suggested_direction == Direction.RIGHT:
            suggest_pos = (head_x + 1, head_y)
        else:
            return
        
        # Draw suggestion if position is valid
        if (0 <= suggest_pos[0] < GameConfig.GRID_WIDTH and 
            0 <= suggest_pos[1] < GameConfig.GRID_HEIGHT):
            
            x, y = suggest_pos
            center_x = x * GameConfig.CELL_SIZE + GameConfig.CELL_SIZE // 2
            center_y = y * GameConfig.CELL_SIZE + GameConfig.CELL_SIZE // 2
            
            # Pulsing yellow indicator
            pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500.0
            alpha = int(100 + 155 * pulse)
            
            pygame.draw.circle(self.screen, Colors.YELLOW, (center_x, center_y), 8)
    
    def draw_hud(self):
        """Draw heads-up display with game info."""
        score_text = self.font_medium.render(f"Score: {self.score}", True, Colors.WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # AI status indicator
        ai_status = "AI: ON" if self.ai_suggestions_enabled else "AI: OFF"
        ai_text = self.font_small.render(ai_status, True, Colors.CYAN)
        self.screen.blit(ai_text, (10, 50))
        
        # Speed indicator
        current_speed = self.ai_controller.current_speed_level
        speed_text = self.font_small.render(f"Speed: {current_speed}", True, Colors.WHITE)
        self.screen.blit(speed_text, (10, 70))
    
    def draw_game_over(self):
        """Draw game over screen with retro styling."""
        overlay = pygame.Surface((GameConfig.WINDOW_WIDTH, GameConfig.WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(Colors.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("GAME OVER", True, Colors.RED)
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, Colors.WHITE)
        restart_text = self.font_small.render("Press SPACE to return to menu", True, Colors.WHITE)
        
        game_over_rect = game_over_text.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 250))
        score_rect = score_text.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 300))
        restart_rect = restart_text.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 350))
        
        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
    
    def draw_pause_overlay(self):
        """Draw pause screen overlay."""
        overlay = pygame.Surface((GameConfig.WINDOW_WIDTH, GameConfig.WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(Colors.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("PAUSED", True, Colors.YELLOW)
        continue_text = self.font_medium.render("Press P to continue", True, Colors.WHITE)
        
        pause_rect = pause_text.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 250))
        continue_rect = continue_text.get_rect(center=(GameConfig.WINDOW_WIDTH // 2, 300))
        
        self.screen.blit(pause_text, pause_rect)
        self.screen.blit(continue_text, continue_rect)
    
    def run(self):
        """Main game loop with retro 60fps target."""
        running = True
        
        while running:
            running = self.handle_input()
            self.update_game()
            self.draw_game()
            self.clock.tick(GameConfig.FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = SnakeGame()
    game.run()