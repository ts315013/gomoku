import gomoku_ai
import sys

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

def debug_112313():
    print("DEBUG: 112313")
    solver = gomoku_ai.GomokuSolver()
    board = [[0]*15 for _ in range(15)]
    
    moves = [
        (1, 7, 7), (2, 6, 6),
        (1, 6, 8), (2, 8, 6),
        (1, 5, 9), (2, 7, 6),
        (1, 4, 10)
    ]
    
    for p, r, c in moves:
        board[r][c] = p
        
    print("-- Candidates Analysis --")
    candidates = solver.get_scored_candidates_test(board, 2)
    
    for i, (move, score) in enumerate(candidates[:5]):
        print(f"#{i+1}: {move} Score={score}")
        
    print("-- Check (3,11) --")
    board[3][11] = 2 # AI blocks
    score_block = solver.evaluate_board_for_test(board, 2)
    print(f"AI Block (3,11): {score_block}")
    
    board[3][11] = 1 # Player wins
    score_win = solver.evaluate_board_for_test(board, 1)
    print(f"Player Win (3,11): {score_win}")

if __name__ == "__main__":
    debug_112313()
