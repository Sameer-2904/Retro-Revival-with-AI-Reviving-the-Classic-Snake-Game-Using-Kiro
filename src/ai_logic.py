"""
AI Logic Module for Retro Revival Snake Game
Implements intelligent features: adaptive difficulty, move suggestions, and smart obstacles.
"""

import random
import math
from typing import List, Tuple, Optional
from utils import Direction, GameConfig

class AIController:
    def __init__(self):
        """Initialize AI controller with performance tracking."""
        self.performance_history = []
        self.current_speed_level = 1
        self.base_speed = GameConfig.BASE_SPEED
        self.last_score = 0
        self.consecutive_deaths = 0
        
        # AI tuning parameters
        self.speed_adjustment_factor = 0.1
        self.difficulty_threshold = 50  # Score threshold for difficulty increases
        self.max_obstacles = 8
        self.suggestion_lookahead = 3  # Steps to look ahead for collision detection
    
    def get_adaptive_speed(self, current_score: int, game_time: int, food_eaten: int) -> int:
        """
        Dynamically adjust game speed based on player performance.
        
        Args:
            current_score: Current player score
            game_time: Time elapsed in milliseconds
            food_eaten: Number of food items consumed
            
        Returns:
            Delay in milliseconds between moves (lower = faster)
        """
        # Calculate performance metrics
        if game_time > 0:
            score_rate = current_score / (game_time / 1000.0)  # Score per second
            survival_time = game_time / 1000.0  # Survival in seconds
        else:
            score_rate = 0
            survival_time = 0
        
        # Base speed adjustment based on score
        speed_multiplier = 1.0
        
        # Increase speed as player improves
        if current_score > self.difficulty_threshold:
            speed_multiplier += (current_score - self.difficulty_threshold) / 100.0
        
        # Adjust based on performance trends
        if len(self.performance_history) >= 3:
            recent_scores = self.performance_history[-3:]
            avg_recent = sum(recent_scores) / len(recent_scores)
            
            if current_score > avg_recent * 1.2:  # Player improving
                speed_multiplier += 0.2
            elif current_score < avg_recent * 0.8:  # Player struggling
                speed_multiplier -= 0.3
        
        # Reduce speed if player died recently multiple times
        if self.consecutive_deaths > 2:
            speed_multiplier -= 0.4
        
        # Calculate final speed
        adjusted_speed = self.base_speed / max(0.3, speed_multiplier)
        self.current_speed_level = int(speed_multiplier * 10) / 10
        
        return max(50, min(500, int(adjusted_speed)))  # Clamp between 50-500ms
    
    def suggest_safe_direction(self, snake: List[Tuple[int, int]], 
                             current_direction: Direction, 
                             obstacles: List[Tuple[int, int]]) -> Optional[Direction]:
        """
        Analyze current situation and suggest safest movement direction.
        
        Args:
            snake: Current snake body positions
            current_direction: Current movement direction
            obstacles: List of obstacle positions
            
        Returns:
            Suggested direction or None if current direction is safe
        """
        head_x, head_y = snake[0]
        
        # Check if current direction leads to immediate collision
        next_pos = self._get_next_position(head_x, head_y, current_direction)
        
        if not self._is_collision(next_pos, snake, obstacles):
            # Current direction is safe, check if it leads to trap
            if not self._leads_to_trap(next_pos, snake, obstacles, current_direction):
                return None  # Current direction is good
        
        # Current direction is dangerous, find alternatives
        safe_directions = []
        
        for direction in Direction:
            if direction == self._get_opposite_direction(current_direction):
                continue  # Can't reverse
                
            test_pos = self._get_next_position(head_x, head_y, direction)
            
            if not self._is_collision(test_pos, snake, obstacles):
                # Check if this direction leads to a trap
                safety_score = self._calculate_safety_score(test_pos, snake, obstacles, direction)
                safe_directions.append((direction, safety_score))
        
        if safe_directions:
            # Return direction with highest safety score
            safe_directions.sort(key=lambda x: x[1], reverse=True)
            return safe_directions[0][0]
        
        return None  # No safe direction found
    
    def _get_next_position(self, x: int, y: int, direction: Direction) -> Tuple[int, int]:
        """Calculate next position based on direction."""
        if direction == Direction.UP:
            return (x, y - 1)
        elif direction == Direction.DOWN:
            return (x, y + 1)
        elif direction == Direction.LEFT:
            return (x - 1, y)
        elif direction == Direction.RIGHT:
            return (x + 1, y)
        return (x, y)
    
    def _is_collision(self, pos: Tuple[int, int], snake: List[Tuple[int, int]], 
                     obstacles: List[Tuple[int, int]]) -> bool:
        """Check if position results in collision."""
        x, y = pos
        
        # Wall collision
        if x < 0 or x >= GameConfig.GRID_WIDTH or y < 0 or y >= GameConfig.GRID_HEIGHT:
            return True
        
        # Snake collision (excluding tail which will move)
        if pos in snake[:-1]:
            return True
        
        # Obstacle collision
        if pos in obstacles:
            return True
        
        return False
    
    def _leads_to_trap(self, pos: Tuple[int, int], snake: List[Tuple[int, int]], 
                      obstacles: List[Tuple[int, int]], direction: Direction) -> bool:
        """
        Check if moving to position leads to a trap within lookahead steps.
        Uses flood fill to determine available space.
        """
        # Simulate snake movement
        simulated_snake = [pos] + snake[:-1]
        
        # Count reachable cells using flood fill
        reachable = self._flood_fill_count(pos, simulated_snake, obstacles)
        
        # If reachable space is less than snake length + buffer, it's likely a trap
        min_space_needed = len(snake) + 5
        return reachable < min_space_needed
    
    def _flood_fill_count(self, start: Tuple[int, int], snake: List[Tuple[int, int]], 
                         obstacles: List[Tuple[int, int]]) -> int:
        """Count reachable cells using flood fill algorithm."""
        visited = set()
        stack = [start]
        count = 0
        
        while stack and count < 100:  # Limit iterations for performance
            pos = stack.pop()
            
            if pos in visited:
                continue
                
            if self._is_collision(pos, snake, obstacles):
                continue
                
            visited.add(pos)
            count += 1
            
            # Add adjacent cells
            x, y = pos
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                adjacent = (x + dx, y + dy)
                if adjacent not in visited:
                    stack.append(adjacent)
        
        return count
    
    def _calculate_safety_score(self, pos: Tuple[int, int], snake: List[Tuple[int, int]], 
                               obstacles: List[Tuple[int, int]], direction: Direction) -> float:
        """Calculate safety score for a position (higher = safer)."""
        x, y = pos
        score = 0.0
        
        # Distance from walls (prefer center)
        wall_distance = min(x, y, GameConfig.GRID_WIDTH - 1 - x, GameConfig.GRID_HEIGHT - 1 - y)
        score += wall_distance * 2
        
        # Distance from snake body
        min_snake_distance = float('inf')
        for segment in snake:
            distance = abs(x - segment[0]) + abs(y - segment[1])
            min_snake_distance = min(min_snake_distance, distance)
        score += min_snake_distance
        
        # Distance from obstacles
        for obstacle in obstacles:
            distance = abs(x - obstacle[0]) + abs(y - obstacle[1])
            score += distance * 0.5
        
        # Available space in direction
        available_space = self._flood_fill_count(pos, [pos] + snake[:-1], obstacles)
        score += available_space * 0.1
        
        return score
    
    def _get_opposite_direction(self, direction: Direction) -> Direction:
        """Get opposite direction."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        return opposites[direction]
    
    def should_add_obstacle(self, current_score: int, current_obstacles: int) -> bool:
        """
        Determine if a new obstacle should be added based on player skill.
        
        Args:
            current_score: Player's current score
            current_obstacles: Number of existing obstacles
            
        Returns:
            True if obstacle should be added
        """
        if current_obstacles >= self.max_obstacles:
            return False
        
        # Add obstacles based on score milestones
        obstacle_thresholds = [100, 200, 350, 500, 700, 900, 1200, 1500]
        
        for i, threshold in enumerate(obstacle_thresholds):
            if current_score >= threshold and current_obstacles <= i:
                return True
        
        return False
    
    def generate_smart_obstacle(self, snake: List[Tuple[int, int]], 
                               food: Tuple[int, int], 
                               existing_obstacles: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
        """
        Generate obstacle placement that creates interesting challenges without being unfair.
        
        Args:
            snake: Current snake positions
            food: Current food position
            existing_obstacles: Existing obstacle positions
            
        Returns:
            New obstacle position or None if no good position found
        """
        attempts = 50
        best_position = None
        best_score = -1
        
        for _ in range(attempts):
            # Generate random position
            x = random.randint(2, GameConfig.GRID_WIDTH - 3)
            y = random.randint(2, GameConfig.GRID_HEIGHT - 3)
            pos = (x, y)
            
            # Skip if position conflicts
            if (pos in snake or pos == food or pos in existing_obstacles):
                continue
            
            # Calculate obstacle placement score
            score = self._evaluate_obstacle_position(pos, snake, food, existing_obstacles)
            
            if score > best_score:
                best_score = score
                best_position = pos
        
        return best_position if best_score > 0 else None
    
    def _evaluate_obstacle_position(self, pos: Tuple[int, int], 
                                   snake: List[Tuple[int, int]], 
                                   food: Tuple[int, int], 
                                   existing_obstacles: List[Tuple[int, int]]) -> float:
        """Evaluate how good an obstacle position is (higher = better)."""
        x, y = pos
        score = 0.0
        
        # Prefer positions that create interesting navigation challenges
        # but don't block essential paths
        
        # Distance from snake head (not too close, not too far)
        head_distance = abs(x - snake[0][0]) + abs(y - snake[0][1])
        if 3 <= head_distance <= 8:
            score += 10
        elif head_distance < 3:
            score -= 20  # Too close, unfair
        
        # Distance from food (should create path complexity, not block access)
        food_distance = abs(x - food[0]) + abs(y - food[1])
        if food_distance > 2:
            score += 5
        else:
            score -= 15  # Too close to food
        
        # Spacing from other obstacles
        min_obstacle_distance = float('inf')
        for obstacle in existing_obstacles:
            distance = abs(x - obstacle[0]) + abs(y - obstacle[1])
            min_obstacle_distance = min(min_obstacle_distance, distance)
        
        if min_obstacle_distance > 3:
            score += 8
        elif min_obstacle_distance < 2:
            score -= 10
        
        # Prefer positions that don't create dead ends
        # Check if obstacle would trap the snake
        test_obstacles = existing_obstacles + [pos]
        if self._creates_unreachable_areas(pos, snake, test_obstacles):
            score -= 25
        
        return score
    
    def _creates_unreachable_areas(self, new_obstacle: Tuple[int, int], 
                                  snake: List[Tuple[int, int]], 
                                  obstacles: List[Tuple[int, int]]) -> bool:
        """Check if adding obstacle creates unreachable areas."""
        # Simple check: ensure snake head can still reach most of the grid
        reachable = self._flood_fill_count(snake[0], snake, obstacles)
        total_cells = GameConfig.GRID_WIDTH * GameConfig.GRID_HEIGHT
        free_cells = total_cells - len(snake) - len(obstacles)
        
        # If less than 70% of free space is reachable, obstacle is problematic
        return reachable < (free_cells * 0.7)
    
    def update_performance_history(self, final_score: int):
        """Update performance tracking for adaptive difficulty."""
        self.performance_history.append(final_score)
        
        # Keep only recent history
        if len(self.performance_history) > 10:
            self.performance_history.pop(0)
        
        # Track consecutive deaths for difficulty adjustment
        if final_score < self.last_score * 0.5:  # Significant score drop
            self.consecutive_deaths += 1
        else:
            self.consecutive_deaths = 0
        
        self.last_score = final_score