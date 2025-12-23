import sys
import os
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ai import GomokuAI

def simulate_game():
    moves_str = [
        "1. 玩家(黑) 7,7",
        "2. 電腦(白) 6,6",
        "3. 玩家(黑) 8,6",
        "4. 電腦(白) 6,8",
        "5. 玩家(黑) 6,7",
        "6. 電腦(白) 5,7",
        "7. 玩家(黑) 7,5",
        "8. 電腦(白) 7,9",
        "9. 玩家(黑) 8,10",
        "10. 電腦(白) 4,6",
        "11. 玩家(黑) 3,5",
        "12. 電腦(白) 5,6",
        "13. 玩家(黑) 7,6",
        "14. 電腦(白) 3,6",
        "15. 玩家(黑) 2,6",
        "16. 電腦(白) 7,4",
        "17. 玩家(黑) 4,4",
        "18. 電腦(白) 5,3",
        "19. 玩家(黑) 9,7",
        "20. 電腦(白) 5,4",
        "21. 玩家(黑) 5,5",
        "22. 電腦(白) 6,5",
        "23. 玩家(黑) 8,3",
        "24. 電腦(白) 10,8",
        "25. 玩家(黑) 8,7",
        "26. 電腦(白) 10,7",
        "27. 玩家(黑) 8,5",
        "28. 電腦(白) 8,4",
        "29. 玩家(黑) 8,8"
    ]

    ai = GomokuAI()
    grid = [[0] * 15 for _ in range(15)]
    
    print("Replaying moves...")
    for move_str in moves_str:
        # Format: "1. Player(Black) R,C"
        parts = move_str.split(' ')
        coord = parts[-1]
        r, c = map(int, coord.split(','))
        
        piece = 1 if '玩家' in move_str else 2
        grid[r][c] = piece
        # print(f"Set {r},{c} to {piece}")

    print("Board state reconstructed.")
    
    # Verify the threat
    # Black pieces at Row 8:
    row_8 = grid[8]
    print(f"Row 8: {row_8}")
    
    # We expect Black (1) at 8,3; 8,5; 8,6; 8,7; 8,8; 8,10
    # White (2) at 8,4
    
    print("Asking AI (Level 4) for move...")
    ai.set_color(2) # AI is White
    
    # We use get_ultimate_move directly to ensure it uses C++
    move = ai.get_ultimate_move(grid, time_limit=5.0)
    
    print(f"AI returned move: {move}")
    
    if move == (8, 9):
        print("SUCCESS: AI successfully blocked the threat.")
    else:
        print(f"FAILURE: AI failed to block. Expected (8, 9), got {move}")

if __name__ == "__main__":
    simulate_game()
