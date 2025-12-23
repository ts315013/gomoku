import json
import sys
import os

def print_board(moves, winner):
    grid = [['.' for _ in range(15)] for _ in range(15)]
    
    # 1=Black, 2=White
    # Parse moves
    # Format: "1. 玩家(黑) 7,7"
    
    for move_str in moves:
        parts = move_str.split(' ')
        # parts[0] like "1."
        # parts[1] like "玩家(黑)" or "電腦(白)"
        # parts[2] like "7,7"
        
        coord = parts[2]
        r, c = map(int, coord.split(','))
        
        player_str = parts[1]
        if "(黑)" in player_str:
            piece = 'X' # Black
        else:
            piece = 'O' # White
            
        grid[r][c] = piece

    # Print header
    print("   " + " ".join([f"{i:2}" for i in range(15)]))
    for r in range(15):
        row_str = f"{r:2} "
        for c in range(15):
            row_str += f" {grid[r][c]} "
        print(row_str)

    print(f"\nWinner: {winner}")

def analyze(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"Analyzing {file_path}")
    print_board(data['moves'], data['winner'])

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze(sys.argv[1])
    else:
        # Default check the latest bad one
        analyze("d:/code/gomoku/saves/20251212_094137_PVE.json")
