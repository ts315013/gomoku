
import json
import os
import sys
from board import Board
from ai import GomokuAI

def parse_move(move_str):
    # Format: "1. 玩家(黑) 7,7"
    parts = move_str.split(" ")
    coords = parts[-1]
    r, c = map(int, coords.split(","))
    is_black = "(黑)" in move_str
    color = 1 if is_black else 2
    return r, c, color

def analyze_game(filename):
    print(f"Analyzing {filename}...")
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)

    moves = data["moves"]
    board = Board(0, 0) # Width/Height don't matter for logic
    ai = GomokuAI()
    
    player_color = 1 # Default
    ai_color = 2    # Default
    
    # Check who is AI?
    # In PVE, if winner is Player(1), AI lost.
    # We want to see AI's moves.
    
    last_move_idx = len(moves) - 1
    
    print(f"Total moves: {len(moves)}")
    print(f"Winner: {data['winner']}")
    
    # Replay moves
    for i, move_str in enumerate(moves):
        r, c, color = parse_move(move_str)
        board.grid[r][c] = color
        
        # We want to analyze the state *before* the losing move, 
        # or where the AI made a mistake.
        # If Player won (Black=1), then AI (White=2) move was at even indices (2, 4, 6...). White moves at 2 (idx 1), 4 (idx 3)...
        # Opponent (Black) moves at odd numbers 1 (idx 0), 3 (idx 2)...
        
        # If Player won, let's look at the last few moves. A loss usually comes from a threat created earlier.
        
    # Let's check specifically for the moment the opponent created a threat that AI couldn't stop.
    # We can use the AI's evaluate function or VCF check on the board states.
    
    board.clear()
    for i, move_str in enumerate(moves):
        r, c, color = parse_move(move_str)
        print(f"Move {i+1}: {move_str}")
        board.grid[r][c] = color
        
        # After a move is made, check if there is an immediate threat?
        # Or better: Ask AI what it thinks of the CURRENT board.
        
        # We are only interested in AI's analysis when it's AI's turn.
        # If Player is Black(1), moves 1, 3, 5...
        # AI is White(2), AI moves at 2, 4, 6... (indices 1, 3, 5...)
        # So we want to analyze the board state *before* AI moves.
        # That is after move 1 (idx 0), move 3 (idx 2), etc.
        
        current_turn_color = 1 if (i + 1) % 2 == 0 else 2 
        # Wait, if move 1 (Black) just happened, next is White(2).
        
        next_to_move = 2 if color == 1 else 1
        
        if next_to_move == ai_color:
            # It's AI's turn.
            # Let's run a quick check using AI's internal logic
            ai.ai_piece = ai_color
            ai.player_piece = 3 - ai_color
            
            # Simple check: Does AI see a win? Does AI see a threat?
            # We don't want to run full minimax for every step, maybe just the last few.
            if i >= len(moves) - 10: # Only analyze last 10 moves
                print(f"--- AI Logic Check at Move {i+1} (Next: AI) ---")
                
                # Check VCF
                opp_vcf, opp_path = ai.solve_vcf(board.grid, ai.player_piece, 15)
                if opp_vcf:
                    print(f"WARNING: AI detected Opponent VCF threat! Path: {opp_path}")
                
                my_vcf, my_path = ai.solve_vcf(board.grid, ai.ai_piece, 15)
                if my_vcf:
                    print(f"AI sees VCF win! Path: {my_path}")
                    
                # Evaluate board
                score = ai.evaluate_board(board.grid)
                print(f"Static Eval Score: {score}")
                
                # What would AI choose?
                if i == len(moves) - 2: # The move just before the last move (AI's last move)
                     # Or the move where AI failed to block.
                     # If Player won at move 33. AI moved at 32. 
                     # Player moved 31 -> created threat -> AI moved 32 (failed to block?) -> Player moved 33 (Win).
                     pass

if __name__ == "__main__":
    saves_dir = "saves"
    files = [f for f in os.listdir(saves_dir) if f.endswith(".json")]
    for f in files:
        path = os.path.join(saves_dir, f)
        analyze_game(path)
        print("="*30)

