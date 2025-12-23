import gomoku_ai
import json
import sys

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

def parse_moves(move_list):
    parsed = []
    for m_str in move_list:
        # Format: "1. 玩家(黑) 7,7"
        parts = m_str.split(' ')
        coord = parts[-1]
        r, c = map(int, coord.split(','))
        
        if "黑" in m_str:
            player = 1
        else:
            player = 2
        parsed.append((player, r, c))
    return parsed

def analyze_game(filename, ai_color_expected):
    print(f"\nAnalyzing {filename}...")
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        with open(filename, 'r', encoding='mbcs') as f: # Fallback
            data = json.load(f)
            
    moves = parse_moves(data['moves'])
    solver = gomoku_ai.GomokuSolver()
    board = [[0]*15 for _ in range(15)]
    
    # Replay up to the last few moves
    for i, (p, r, c) in enumerate(moves):
        board[r][c] = p
        
        # Check specific turning points or just end state
        if i >= len(moves) - 5: # Look at last 5 moves
            score1 = solver.evaluate_board_for_test(board, 1)
            score2 = solver.evaluate_board_for_test(board, 2)
            print(f"M{i+1}: P{p} ({r},{c}) -> S1={score1}, S2={score2}")
            # If AI lost, check if it missed a threat
            # AI color expected is usually the loser in this analysis context
            
    print(f"Winner: {data['winner']}")

def main():
    # 1. 114720: AI (2, White) lost.
    analyze_game('d:/code/gomoku/saves/20251212_114720_PVE.json', 2)
    
    # 2. 120028: AI (1, Black) lost.
    analyze_game('d:/code/gomoku/saves/20251212_120028_PVE.json', 1)

if __name__ == "__main__":
    main()
