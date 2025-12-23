import sys
import os

# Ensure we are in the correct directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from ai import GomokuAI

def test_integration():
    print("Initializing GomokuAI...")
    ai = GomokuAI()
    
    # Mock board (empty)
    grid = [[0]*15 for _ in range(15)]
    
    print("Testing Level 4 (Ultimate) Evaluation Logic...")
    
    # Scene 1: Opponent (Player 1) has a 3-in-a-row at (7,7) to (7,9). AI (Player 2) should block or attack.
    # Player: 1 (Black), AI: 2 (White)
    grid[7][7] = 1
    grid[7][8] = 1
    grid[7][9] = 1
    # Expect AI to block at (7,6) or (7,10)
    
    try:
        move = ai.get_move(grid, level=4)
        print(f"Scenario 1 (Block 3): AI Move: {move}")
        
        if move in [(7, 6), (7, 10)]:
            print("SUCCESS: AI blocked the 3-in-a-row.")
        else:
            print(f"WARNING: AI did not block as expected. Move: {move}")

    except Exception as e:
        print(f"FAILURE: Exception occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_integration()
