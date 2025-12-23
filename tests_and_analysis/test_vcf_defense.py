import gomoku_ai
import sys

def test_vcf_defense():
    print("Testing VCF Defense in C++ Module...")
    solver = gomoku_ai.GomokuSolver()
    
    # 建立一個必敗局面 (對手有 VCF)
    # Opponent (Black, 1) has:
    # Row 7: X X X (7,7), (7,8), (7,9) -> Live 3
    # AI (White, 2)
    # If AI moves elsewhere, Opponent plays (7,10) -> Live 4 (Win next)
    # Or Opponent plays (7,6) -> Live 4
    
    board = [[0]*15 for _ in range(15)]
    board[7][7] = 1
    board[7][8] = 1
    board[7][9] = 1
    
    print("\nScenario 1: Opponent has Live 3 at 7,7 to 7,9")
    # AI (2) MUST block at (7,6) or (7,10)
    move = solver.get_best_move(board, 2)
    print(f"AI Move: {move}")
    
    if move in [(7,6), (7,10)]:
        print("PASS: AI blocked the Live 3 threat.")
    else:
        print(f"FAIL: AI failed to block. Move: {move}")

    # Scenario 2: Defense against Dash 4 (Sleep 4)
    # Opponent has 1 1 1 0 1 (Sleep 4 if fills the hole)
    # Row 8: 1 at (8,5), (8,6), (8,7) ... gap ... (8,9)
    # Actually standard Sleep 4: 1 1 1 1 blocked one side.
    # Let's try 1 1 1 0 1 pattern (Jump 4 threat if 0 is filled)
    
    board = [[0]*15 for _ in range(15)]
    # Opponent
    board[8][5] = 1
    board[8][6] = 1
    board[8][7] = 1
    # gap at 8,8
    board[8][9] = 1
    
    # If 1 plays at 8,8 -> 11111 (Win)
    # So 8,8 is a winning move for Opponent.
    # AI MUST block at 8,8.
    
    print("\nScenario 2: Opponent has 1-1-1-0-1 threat at Row 8")
    move = solver.get_best_move(board, 2)
    print(f"AI Move: {move}")
    
    if move == (8,8):
        print("PASS: AI blocked the win at (8,8).")
    else:
        print(f"FAIL: AI failed to block. Move: {move}")

if __name__ == "__main__":
    test_vcf_defense()
