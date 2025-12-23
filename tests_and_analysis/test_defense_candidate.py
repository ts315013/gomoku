import gomoku_ai
import sys

def test_defense_candidate():
    print("Testing Defense Candidate Selection...")
    solver = gomoku_ai.GomokuSolver()
    
    # 重現 20251212_094137_PVE.json 第 24 手的致命失誤
    # 盤面狀況 (黑=Player=1, 白=AI=2)
    # 玩家在 (6,5), (7,4), (8,3) 形成反斜向活三
    # 下一步玩家若下 (9,2) 或 (5,6) 都可形成活四
    # AI 必須擋在 (9,2) 或 (5,6)
    
    board = [[0]*15 for _ in range(15)]
    
    # Setup the board state based on log
    # Black: 7,7; 8,8; 7,6; 9,7; 5,7; 9,3; 8,3; 6,5; 10,6; 11,5; 10,4; 7,4; 9,2 (No, 9,2 is move 25)
    # Let's recreate moves 1-23
    moves = [
        (1, 7, 7), (2, 6, 6), (1, 8, 8), (2, 8, 6),
        (1, 7, 6), (2, 7, 5), (1, 9, 7), (2, 8, 4),
        (1, 5, 7), (2, 8, 7), (1, 9, 3), (2, 8, 5),
        (1, 8, 3), (2, 9, 5), (1, 6, 5), (2, 7, 3),
        (1, 10, 6), (2, 7, 9), (1, 11, 5), (2, 12, 4),
        (1, 10, 4), (2, 12, 6), (1, 7, 4)
    ]
    
    for (p, r, c) in moves:
        board[r][c] = p
        
    print("Board state initialized up to move 23 (Black 7,4).")
    # Now it is AI (White, 2)'s turn.
    # Threat: Black has (6,5), (7,4), (8,3) - Live 3.
    # Critical defensive points: (5,6) and (9,2).
    
    # Check what AI selects
    move = solver.get_best_move(board, 2)
    print(f"AI Selected Move: {move}")
    
    if move in [(5,6), (9,2)]:
        print("PASS: AI blocked the Live 3.")
    else:
        print(f"FAIL: AI missed the block. Move: {move}")
        # Let's see if it chose something irrelevant like 4,7
        if move == (4,7):
             print("FAIL: AI repeated the bad move (4,7).")

if __name__ == "__main__":
    test_defense_candidate()
