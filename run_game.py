#!/usr/bin/env python3
"""
Quick launcher for Retro Revival AI Snake Game
Handles import paths and provides helpful error messages.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    """Launch the game with error handling."""
    try:
        import pygame
        print("🐍 Starting Retro Revival AI Snake...")
        print("🤖 AI features: Adaptive difficulty, move suggestions, smart obstacles")
        print("🎮 Controls: WASD/Arrow keys to move, P to pause, Space to start")
        print("=" * 60)
        
        from game import SnakeGame
        game = SnakeGame()
        game.run()
        
    except ImportError as e:
        print("❌ Missing dependency!")
        print(f"Error: {e}")
        print("\n💡 To fix this, run:")
        print("   pip install -r requirements.txt")
        print("\nThen try running the game again.")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Game error: {e}")
        print("\n🔧 If this persists, check that all files are present:")
        print("   - src/game.py")
        print("   - src/ai_logic.py") 
        print("   - src/utils.py")
        sys.exit(1)

if __name__ == "__main__":
    main()