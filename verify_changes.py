import gomoku_ai
import time
import sys

def verify_changes():
    print("Verifying Gomoku AI Changes...")
    solver = gomoku_ai.GomokuSolver()
    
    # Create an empty board (all zeros)
    # The C++ solver expects a 15x15 board passed as list of lists
    board = [[0 for _ in range(15)] for _ in range(15)]
    
    # Place a piece in the center to ensure it's not empty and triggers search
    board[7][7] = 1 # Player 1 (Black) in center
    
    print("Starting AI search (Time limit: 60s)...")
    start = time.time()
    
    # We want to see the stdout from C++ (Depth X ...)
    # Note: capturing C++ stdout in python is tricky, but it should show up in the terminal output of run_command.
    
    # Use a small time limit to ensure it returns quickly if we just want to see the depth sequence,
    # BUT the user wants the new sequence: 2, 4, 5, 6, 7.
    # To see all of them, we need enough time. 
    # Let's set limit to 1.5 seconds, which should be enough for low depths, 
    # but maybe not enough for depth 6/7 depending on complexity.
    # Actually, empty board + 1 piece is very simple, it should reach max depth very fast.
    
    move = solver.get_best_move(board, 2, 60.0) 
    
    end = time.time()
    print(f"AI returned move: {move}")
    print(f"Total time: {end - start:.4f}s")

if __name__ == "__main__":
    verify_changes()
