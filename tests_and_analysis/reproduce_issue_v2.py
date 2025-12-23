import sys
import os
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ai import GomokuAI

def simulate_new_issue():
    # New game record from 11:41
    moves_str = [
        "1. 電腦(黑) 7,7",
        "2. 玩家(白) 6,8",
        "3. 電腦(黑) 5,7",
        "4. 玩家(白) 4,6",
        "5. 電腦(黑) 6,7",
        "6. 玩家(白) 4,7",
        "7. 電腦(黑) 8,7",
        "8. 玩家(白) 9,7",
        "9. 電腦(黑) 4,8",
        "10. 玩家(白) 6,6",
        "11. 電腦(黑) 5,8",
        "12. 玩家(白) 5,6",
        "13. 電腦(黑) 7,6",
        "14. 玩家(白) 3,6"
    ]
    # Next move AI (Black) played 8,5 (Move 15) which failed to block White's win at (2,6).
    # White has 3,6; 4,6; 5,6; 6,6. Blocked at 7,6. But open at 2,6.
    # This is a Dash 4 (or effectively Live 4 if 2,6 is open).
    # White plays 2,6 -> Win.

    ai = GomokuAI()
    grid = [[0] * 15 for _ in range(15)]
    
    print("Replaying moves...")
    for move_str in moves_str:
        parts = move_str.split(' ')
        coord = parts[-1]
        r, c = map(int, coord.split(','))
        
        # Here: AI is Black (1). User is White (2).
        # "電腦(黑)" -> piece 1 (Black, AI)
        # "玩家(白)" -> piece 2 (White, Player)
        
        piece = 1 if '電腦' in move_str else 2
        grid[r][c] = piece
        
    print("Board state reconstructed.")
    
    # Check White (2) column 6
    col_6 = [grid[r][6] for r in range(15)]
    print(f"Col 6: {col_6}")
    # Expected: ..., 2, 2, 2, 2, 1, ...
    # indices: 3,4,5,6 is 2. 7 is 1.
    
    print("Asking AI (Level 4, Black) for move...")
    ai.set_color(1) # AI is Black
    
    move = ai.get_ultimate_move(grid, time_limit=5.0)
    
    print(f"AI returned move: {move}")
    
    if move == (2, 6):
        print("SUCCESS: AI blocked the win at (2, 6).")
    else:
        print(f"FAILURE: AI failed to block. Expected (2, 6), got {move}")

if __name__ == "__main__":
    simulate_new_issue()
