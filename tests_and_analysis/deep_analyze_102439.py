import json
import sys

def check_line(board, r, c, dr, dc, piece):
    count = 0
    # forward
    curr_r, curr_c = r, c
    while 0 <= curr_r < 15 and 0 <= curr_c < 15 and board[curr_r][curr_c] == piece:
        count += 1
        curr_r += dr
        curr_c += dc
    
    # backward
    curr_r, curr_c = r - dr, c - dc
    while 0 <= curr_r < 15 and 0 <= curr_c < 15 and board[curr_r][curr_c] == piece:
        count += 1
        curr_r -= dr
        curr_c -= dc
        
    return count

def analyze_102439():
    file_path = "d:/code/gomoku/saves/20251212_102439_PVE.json"
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    moves = data['moves']
    board = [[0]*15 for _ in range(15)]
    
    print(f"Replaying {len(moves)} moves...")
    
    for i, move_str in enumerate(moves):
        # Parse "1. Player(Color) R,C"
        parts = move_str.split(' ')
        coord_part = parts[2]
        r, c = map(int, coord_part.split(','))
        
        # Determine piece: 1=Black, 2=White
        # In this file, AI is Black(1), Player is White(2)
        if "(黑)" in parts[1]:
            piece = 1
        else:
            piece = 2
            
        if board[r][c] != 0:
            print(f"ERROR at Move {i+1}: Local {r},{c} is already occupied by {board[r][c]}")
            return

        board[r][c] = piece
        print(f"Move {i+1}: {parts[1]} ({piece}) at {r},{c}")
        
        # Check victory
        for dr, dc in [(0,1), (1,0), (1,1), (1,-1)]:
            cnt = check_line(board, r, c, dr, dc, piece)
            if cnt >= 5:
                print(f"Move {i+1} created a line of {cnt} (Direction {dr},{dc})")
                if i != len(moves) - 1:
                    print(f"WARNING: Game continued after win at Move {i+1}")

    final_winner = data['winner']
    print(f"Reported Winner: {final_winner}")
    
    current_piece = 1 # AI
    # Check winning line for AI
    has_win = False
    for r in range(15):
        for c in range(15):
            if board[r][c] == 1:
                for dr, dc in [(0,1), (1,0), (1,1), (1,-1)]:
                    if check_line(board, r, c, dr, dc, 1) >= 5:
                        print(f"Confirmed Black Win at {r},{c} Dir {dr},{dc}")
                        has_win = True
    
    if not has_win:
        print("ERROR: Black is reported winner but no 5-in-a-row found.")
    else:
        print("Verification Successful: Black has valid winning line.")

if __name__ == "__main__":
    analyze_102439()
