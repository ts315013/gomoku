
import sys
import os
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    import gomoku_ai
except ImportError:
    # Try compiling in-place if not found, but usually we expect it to be there
    print("Error: gomoku_ai module not found. Please compile it first.")
    sys.exit(1)

def run_benchmark():
    print("Starting AI Benchmark...")
    
    # Create a complex board state (Mid-game)
    # 0: Empty, 1: Black (AI), 2: White (Opponent)
    grid = [[0 for _ in range(15)] for _ in range(15)]
    
    # Setup some stones to force calculation (Standard Opening - Long Pro roughly)
    moves = [
        (7, 7, 1), # Black center
        (8, 8, 2), # White
        (9, 6, 1), # Black
        (9, 7, 2), # White
        (6, 8, 1), # Black
        (7, 8, 2), # White Block
        (6, 7, 1), # Black
        (10, 5, 2), # White
        (5, 9, 1),
        (4, 10, 2)
    ]
    
    for r, c, p in moves:
        grid[r][c] = p
        
    solver = gomoku_ai.GomokuSolver()
    
    # Run for a fixed time (e.g., 5 seconds)
    time_limit = 5.0
    print(f"Running AI for {time_limit} seconds...")
    
    start_time = time.time()
    # Note: get_best_move signature might change, currently: grid, player, time_limit
    best_move = solver.get_best_move(grid, 1, time_limit)
    end_time = time.time()
    
    elapsed = end_time - start_time
    print(f"Benchmark completed in {elapsed:.4f} seconds.")
    print(f"Best Move: {best_move}")
    
    # In a real scenario we would like to extract nodes count and depth from C++
    # But current python binding might not expose it easily unless we print it from C++.
    # So we rely on C++ stdout output for now:
    # "[CPP] Searching Depth X..."
    # "[CPP] Nodes checked: X" (We should add this to C++ if missing)

if __name__ == "__main__":
    run_benchmark()
