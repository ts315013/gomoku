import gomoku_ai
import sys

try:
    print(f"Module file: {gomoku_ai.__file__}")
    solver = gomoku_ai.GomokuSolver()
    board = [[0]*15 for _ in range(15)]
    move = solver.get_best_move(board, 1)
    print(f"Test Successful: Best move received: {move}")
except Exception as e:
    print(f"Test Failed: {e}")
    sys.exit(1)
