import gomoku_ai
import time

def test_time_limit():
    print("Testing Time Limit...")
    solver = gomoku_ai.GomokuSolver()
    board = [[0]*15 for _ in range(15)]
    
    # Just put some pieces to make it think a bit (or empty is fine for depth test)
    board[7][7] = 1
    
    start = time.time()
    # Limit 1.5 seconds
    limit = 1.5
    move = solver.get_best_move(board, 2, float(limit))
    duration = time.time() - start
    
    print(f"Move: {move}, Duration: {duration:.4f}s")
    
    if duration < limit + 0.5: # Allow small overhead
        print("PASS: Time limit respected.")
    else:
        print(f"FAIL: Exceeded time limit significantly. Limit={limit}, Actual={duration}")

if __name__ == "__main__":
    test_time_limit()
