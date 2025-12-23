import random


class GomokuAI:
    def __init__(self):
        self.grid_count = 15
        self.player_piece = 1
        self.ai_piece = 2

        # Zobrist Hashing 初始化
        self.zobrist_table = [[[random.getrandbits(64) for _ in range(2)] for _ in range(15)] for _ in range(15)]
        self.zobrist_turn = random.getrandbits(64) # 用於區分輪到誰下 (Black/White to move)
        self.current_hash = 0
        self.transposition_table = {}  # {hash: (score, depth, flag)}
        self.score_cache = {} # {tuple_line_content_and_piece: score}

        self.position_weights = [
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
            [0, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 0],
            [0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 5, 5, 5, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 5, 6, 5, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 5, 5, 5, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0],
            [0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0],
            [0, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 0],
            [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        ]

    def set_color(self, ai_color):
        self.ai_piece = ai_color
        self.player_piece = 3 - ai_color

    def get_move(self, grid, level, time_limit=-1):
        if self.is_board_empty(grid):
            return (7, 7)

        if level == 1:
            return self.get_easy_move(grid)
        elif level == 2:
            return self.get_medium_move(grid)
        elif level == 3:
            return self.get_hard_move(grid)
        elif level == 4:
            return self.get_ultimate_move(grid, time_limit)
        return self.get_easy_move(grid)

    def is_board_empty(self, grid):
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if grid[r][c] != 0:
                    return False
        return True

    def get_valid_moves(self, grid):
        moves = []
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if grid[r][c] == 0:
                    moves.append((r, c))
        return moves

    def get_moves_near_pieces(self, grid, radius=4):
        valid_moves = set()
        has_pieces = False
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if grid[r][c] != 0:
                    has_pieces = True
                    r_min = max(0, r - radius)
                    r_max = min(self.grid_count, r + radius + 1)
                    c_min = max(0, c - radius)
                    c_max = min(self.grid_count, c + radius + 1)
                    for i in range(r_min, r_max):
                        for j in range(c_min, c_max):
                            if grid[i][j] == 0:
                                valid_moves.add((i, j))
        if not has_pieces:
            return sorted(self.get_valid_moves(grid))
        if not valid_moves:
            return sorted(self.get_valid_moves(grid))
        # [修正] 轉為 list 並排序，確保每次執行結果一致 (Deterministic)
        return sorted(list(valid_moves))

    def check_consecutive(self, grid, row, col, piece, target_count):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            r, c = row + dr, col + dc
            while (
                0 <= r < self.grid_count
                and 0 <= c < self.grid_count
                and grid[r][c] == piece
            ):
                count += 1
                r += dr
                c += dc
            r, c = row - dr, col - dc
            while (
                0 <= r < self.grid_count
                and 0 <= c < self.grid_count
                and grid[r][c] == piece
            ):
                count += 1
                r -= dr
                c -= dc
            if count >= target_count:
                return True
        return False

    def find_winning_move(self, grid, piece_type):
        moves = self.get_moves_near_pieces(grid, 1)
        for r, c in moves:
            grid[r][c] = piece_type
            if self.check_consecutive(grid, r, c, piece_type, 5):
                grid[r][c] = 0
                return (r, c)
            grid[r][c] = 0
        return None

    def check_open_pattern(self, grid, row, col, piece, length):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            r_plus, c_plus = row + dr, col + dc
            while (
                0 <= r_plus < self.grid_count
                and 0 <= c_plus < self.grid_count
                and grid[r_plus][c_plus] == piece
            ):
                count += 1
                r_plus += dr
                c_plus += dc
            r_minus, c_minus = row - dr, col - dc
            while (
                0 <= r_minus < self.grid_count
                and 0 <= c_minus < self.grid_count
                and grid[r_minus][c_minus] == piece
            ):
                count += 1
                r_minus -= dr
                c_minus -= dc

            if count == length:
                open_plus = (
                    0 <= r_plus < self.grid_count
                    and 0 <= c_plus < self.grid_count
                    and grid[r_plus][c_plus] == 0
                )
                open_minus = (
                    0 <= r_minus < self.grid_count
                    and 0 <= c_minus < self.grid_count
                    and grid[r_minus][c_minus] == 0
                )
                if open_plus and open_minus:
                    return True
        return False

    def find_open_pattern_move(self, grid, piece_type, length):
        moves = self.get_moves_near_pieces(grid, 1)
        for r, c in moves:
            grid[r][c] = piece_type
            if self.check_open_pattern(grid, r, c, piece_type, length):
                grid[r][c] = 0
                return (r, c)
            grid[r][c] = 0
        return None

    # --- 初級 (Easy) ---
    def get_easy_move(self, grid):
        win = self.find_winning_move(grid, self.ai_piece)
        if win:
            print("AI (初級): 收頭！")
            return win
        block = self.find_winning_move(grid, self.player_piece)
        if block:
            print("AI (初級): 擋連5！")
            return block
        block_3 = self.find_open_pattern_move(grid, self.player_piece, 4)
        if block_3:
            print("AI (初級): 擋活3！")
            return block_3
        make_4 = self.find_open_pattern_move(grid, self.ai_piece, 4)
        if make_4:
            print("AI (初級): 衝活4！")
            return make_4
        make_3 = self.find_open_pattern_move(grid, self.ai_piece, 3)
        if make_3:
            print("AI (初級): 組活3")
            return make_3
        make_2 = self.find_open_pattern_move(grid, self.ai_piece, 2)
        if make_2:
            print("AI (初級): 延續")
            return make_2
        near_moves = self.get_moves_near_pieces(grid, radius=2)
        if near_moves:
            return random.choice(near_moves)
        all_moves = self.get_valid_moves(grid)
        if all_moves:
            return random.choice(all_moves)
        return None

    # --- 中級 (Medium) ---
    def get_medium_move(self, grid):
        best_score = -float("inf")
        best_moves = []
        moves = self.get_moves_near_pieces(grid, radius=3)
        for r, c in moves:
            score_attack = self.evaluate_position(grid, r, c, self.ai_piece)
            score_defense = self.evaluate_position(grid, r, c, self.player_piece)
            pos_score = self.position_weights[r][c]
            total_score = score_attack + (score_defense * 1.0) + pos_score
            if total_score > best_score:
                best_score = total_score
                best_moves = [(r, c)]
            elif total_score == best_score:
                best_moves.append((r, c))
        if best_moves:
            return random.choice(best_moves)
        return self.get_easy_move(grid)
    
    # --- Zobrist Hashing Helpers ---
    def calculate_zobrist_hash(self, grid):
        h = 0
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                piece = grid[r][c]
                if piece != 0:
                    # piece 1 -> index 0, piece 2 -> index 1
                    h ^= self.zobrist_table[r][c][piece - 1]
        
        # 這裡假設 calculate_zobrist_hash 被呼叫時，我們需要根據當前盤面上的棋子數量判斷是誰的回合？
        # 或者是外部呼叫者負責處理 Turn Hash。
        # 為了簡化，get_hard_move 會在初始時手動 XOR zobrist_turn (因為那是 AI 的回合)
        return h

    def update_hash(self, current_hash, row, col, piece):
        """增量更新 Hash"""
        # 1. 更新棋子位置 (XOR)
        h = current_hash ^ self.zobrist_table[row][col][piece - 1]
        # 2. 切換回合權 (XOR Turn Hash)
        # 因為這是在 Minimax 中模擬下子，下一步就是換對方下，所以要 XOR Turn
        return h ^ self.zobrist_turn

    # --- 終極 (Ultimate) - C語言 AI ---
    def get_ultimate_move(self, grid, time_limit=-1):
        try:
            import gomoku_ai
        except ImportError:
            print("AI (終極): 尚未編譯 C++ 模組 (gomoku_ai.pyd)。")
            print("請先參照專案文件編譯 cpp/ 目錄下的原始碼。")
            return None

        print(f"AI (終極): C++ 核心啟動... (限時: {time_limit})")
        try:
            solver = gomoku_ai.GomokuSolver()
            # 呼叫 C++ 函式
            import time
            start_time = time.time()
            move = solver.get_best_move(grid, self.ai_piece, float(time_limit))
            end_time = time.time()
            elapsed = end_time - start_time
            
            # C++ 回傳 pair<int, int> 會被轉為 Python tuple
            print(f"AI (終極): C++ 運算結果 {move}, 耗時: {elapsed:.4f} 秒")
            return move
        except Exception as e:
            print(f"AI (終極): 執行錯誤: {e}")
            return None

    # --- 高級 (Hard) - Zobrist + Table Lookup + Incremental ---
    def get_hard_move(self, grid):
        print("AI (高級): 啟動...")
        
        # 1. 必勝/必防檢查
        win = self.find_winning_move(grid, self.ai_piece)
        if win: return win
        block = self.find_winning_move(grid, self.player_piece)
        if block: return block
        
        # 2. VCF
        print("AI (高級): 檢查 VCF...", end=" ")
        vcf_found, vcf_move = self.solve_vcf(grid, self.ai_piece, depth=15)
        if vcf_found: 
            print(f"發現 VCF 路徑！下在 {vcf_move}")
            return vcf_move

        print("AI (高級): 檢查對手 VCF...", end=" ")
        opp_vcf_found, opp_vcf_move = self.solve_vcf(grid, self.player_piece, depth=15)
        if opp_vcf_found: 
            print(f"發現對手 VCF 威脅！緊急阻擋於 {opp_vcf_move}")
            return opp_vcf_move
        print("無威脅。")

        # 3. 初始化 Hash (Lazy check)
        self.current_hash = self.calculate_zobrist_hash(grid)
        # 因為現在是 AI 的回合 (get_hard_move 被呼叫)，所以我們要確保 Hash 狀態包含 "AI to move"
        # 這裡的假設是：預設的 calculate_zobrist_hash 是純盤面 (無 Side to move)
        # 所以我們要把 "AI Side" 的特徵加入 (假設 zobrist_turn 代表 Side A, 不加代表 Side B)
        # 為了統一切換邏輯：
        #   State 0: Player to move (不加 zobrist_turn)
        #   State 1: AI to move (加 zobrist_turn)
        # get_hard_move 是輪到 AI，所以加上
        self.current_hash ^= self.zobrist_turn
        
        # 4. 迭代加深搜尋 (Iterative Deepening)
        # 從淺層開始搜尋，利用淺層的最佳結果來排序深層的搜尋 (Move Ordering)
        best_move = None
        best_score = -float("inf")
        
        max_depth = 4
        current_best_move = None # 保存上一層的最佳步
        
        for d in range(2, max_depth + 1):
            print(f"AI (高級): 迭代搜尋 Depth={d}...", end=" ")
            
            alpha = -float("inf")
            beta = float("inf")
            
            # 取得候選步 (傳入 killer_move 進行排序優化)
            candidates = self.get_sorted_candidates(grid, killer_move=current_best_move)
            if not candidates:
                break
                
            top_candidates = candidates[:15]
            
            iteration_best_move = None
            iteration_best_score = -float("inf")

            for r, c in top_candidates:
                grid[r][c] = self.ai_piece
                new_hash = self.update_hash(self.current_hash, r, c, self.ai_piece)
                
                score = self.minimax(grid, d - 1, alpha, beta, False, new_hash)
                
                grid[r][c] = 0
                
                if score > iteration_best_score:
                    iteration_best_score = score
                    iteration_best_move = (r, c)
                
                alpha = max(alpha, score)
                if beta <= alpha:
                    break
            
            if iteration_best_move:
                current_best_move = iteration_best_move
                best_move = iteration_best_move
                best_score = iteration_best_score
                print(f"Best: {best_move} Score: {best_score}")
        
        print(f"AI (高級): 決策完成 {best_move}, 最終分數: {best_score}")
        return best_move if best_move else self.get_medium_move(grid)

    def minimax(self, grid, depth, alpha, beta, maximizing_player, current_hash):
        # 查表 (Transposition Table)
        if current_hash in self.transposition_table:
            score, stored_depth, flag = self.transposition_table[current_hash]
            if stored_depth >= depth:
                if flag == 'EXACT':
                    return score
                elif flag == 'LOWERBOUND':
                    alpha = max(alpha, score)
                elif flag == 'UPPERBOUND':
                    beta = min(beta, score)
                if alpha >= beta:
                    return score

        if depth == 0:
            val = self.evaluate_board_optimized(grid)
            self.transposition_table[current_hash] = (val, depth, 'EXACT')
            return val

        candidates = self.get_moves_near_pieces(grid, radius=1)
        if not candidates:
            val = self.evaluate_board_optimized(grid)
            self.transposition_table[current_hash] = (val, depth, 'EXACT')
            return val

        if maximizing_player:
            max_eval = -float("inf")
            for r, c in candidates:
                grid[r][c] = self.ai_piece
                next_hash = self.update_hash(current_hash, r, c, self.ai_piece)
                
                eval = self.minimax(grid, depth - 1, alpha, beta, False, next_hash)
                
                grid[r][c] = 0
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            
            flag = 'EXACT'
            if max_eval <= alpha: flag = 'UPPERBOUND'
            self.transposition_table[current_hash] = (max_eval, depth, flag)
            return max_eval
        else:
            min_eval = float("inf")
            for r, c in candidates:
                grid[r][c] = self.player_piece
                next_hash = self.update_hash(current_hash, r, c, self.player_piece)
                
                eval = self.minimax(grid, depth - 1, alpha, beta, True, next_hash)
                
                grid[r][c] = 0
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            
            self.transposition_table[current_hash] = (min_eval, depth, 'EXACT')
            return min_eval

    # --- VCF (Victory by Continuous Four) ---
    def find_vcf_attack_moves(self, grid, color):
        """找出所有能形成四連線 (衝四或活四) 的步數"""
        candidates = []
        moves = self.get_moves_near_pieces(grid, radius=1)

        for r, c in moves:
            grid[r][c] = color
            # 檢查是否形成 4 (衝四或活四)
            # 這裡我們需要一個能判斷是否形成 4 的函式
            # 利用 check_consecutive 判斷是否連成 4
            if self.check_consecutive(grid, r, c, color, 4):
                candidates.append((r, c))
            grid[r][c] = 0
        return candidates

    def get_all_defense_moves(self, grid, color):
        """找出對手所有可能的防守點 (針對衝四/活三威脅)"""
        # 在 VCF 中，我們剛下了一子 (color)，這一步產生了威脅
        # 對手 (3-color) 必須防守
        # 防守的定義：阻止 color 下一步連成 5
        # 所以對手的防守點 = color 下一步能連成 5 的點 (Winning Moves for color)
        
        # 找出 color 能獲勝的所有點
        win_moves = []
        moves = self.get_moves_near_pieces(grid, radius=1) # 只需要檢查剛下的子附近? 為了安全檢查全盤或是局部
        
        # 優化：我們只需要檢查攻擊方(color)剛下的那個位置附近的 winning moves
        # 但為了通用性與簡潔，我們先用 find_winning_move 的邏輯找所有贏點
        # 注意：find_winning_move 只回傳一個。我們需要找出「所有」。
        
        candidates = []
        for r, c in moves:
            grid[r][c] = color
            if self.check_consecutive(grid, r, c, color, 5):
                candidates.append((r, c))
            grid[r][c] = 0
            
        return candidates

    def solve_vcf(self, grid, color, depth):
        """
        遞迴尋找 VCF 路徑 (AND/OR Tree)
        OR Node (攻擊方): 只要有一個攻擊步能贏，就回傳 True
        AND Node (防守方): 對手所有有效的防守步，我們都必須能贏，才算 True
        """
        if depth == 0:
            return False, None

        # 1. OR 層：找出所有攻擊步
        attack_moves = self.find_vcf_attack_moves(grid, color)

        for r, c in attack_moves:
            grid[r][c] = color
            
            # --- 立即獲勝檢查 ---
            if self.check_consecutive(grid, r, c, color, 5):
                grid[r][c] = 0
                return True, (r, c)
            
            if self.check_open_pattern(grid, r, c, color, 4):
                grid[r][c] = 0
                return True, (r, c)
                
            # --- AND 層：檢查對手的所有防守 ---
            # 找出對手所有能阻止我方連五的點
            defense_moves = self.get_all_defense_moves(grid, color)
            
            # 如果對手沒有防守點 (或是防不住)，代表我方有多重威脅 -> 贏了
            # (例如：產生雙四，對手擋一個，另一個還是贏)
            # get_all_defense_moves 回傳的是「我方能贏的點」(即對手必須擋的點)
            # 如果 count > 1，代表我有 >1 個必勝點，對手一次只能擋一個 -> 我必勝
            if len(defense_moves) > 1:
                grid[r][c] = 0
                return True, (r, c)
            
            if not defense_moves:
                 # 理論上這裡不應該發生，因為我們上面已經檢查過 check_consecutive=5
                 # 除非這一步沒有造成威脅？但 attack_moves 應該保證形成了 4
                 # 這種情況可能是死四？(被擋住了)，或是程式邏輯漏了
                 # 保守起見，視為沒路
                 grid[r][c] = 0
                 continue

            # 對手只有一個防守點 (或是我們只考慮單一防守路徑，符合 VCF 定義)
            # 在這裏，原本的邏輯是「對手擋這個，我還能不能贏」
            # robust 邏輯是「對手擋這個，我還能不能贏」 (因為只有一個)
            # 但如果未來擴充 VCT (活三會有兩個擋點)，這裡就會有 loop
            
            all_defenses_defeated = True
            defense_move = defense_moves[0] # 取第一個 (針對衝四通常只有這一個)
            
            dr, dc = defense_move
            grid[dr][dc] = 3 - color # 對手防守
            
            # 遞迴
            found, _ = self.solve_vcf(grid, color, depth - 1)
            
            grid[dr][dc] = 0 # 復原
            
            if not found:
                all_defenses_defeated = False
            
            grid[r][c] = 0 # 復原自己
            
            if all_defenses_defeated:
                return True, (r, c)

        return False, None


    def get_sorted_candidates(self, grid, killer_move=None):
        """取得候選步並依照啟發式分數排序"""
        moves = self.get_moves_near_pieces(grid, radius=2)
        scored_moves = []
        for r, c in moves:
            # 如果是 killer_move，給予極高分，確保排在第一位
            if killer_move and (r, c) == killer_move:
                scored_moves.append(((r, c), float('inf')))
                continue
                
            # 簡單評估：攻擊 + 防守 + 位置
            score_attack = self.evaluate_position(grid, r, c, self.ai_piece)
            score_defense = self.evaluate_position(grid, r, c, self.player_piece)
            pos_score = self.position_weights[r][c]
            # 稍微偏重攻擊與防守
            total = score_attack + score_defense + pos_score
            scored_moves.append(((r, c), total))

        # 分數高的排前面
        scored_moves.sort(key=lambda x: x[1], reverse=True)
        return [x[0] for x in scored_moves]


    def evaluate_board(self, grid):
        """全盤評估函數"""
        ai_score = 0
        player_score = 0

        # 掃描全盤計算分數 (只計算有棋子的區域)
        # 為了效能，我們只對「有棋子」的位置進行 evaluate_position 加總
        # 但 evaluate_position 本身是計算「某個位置下子後的分數」，這裡需要調整概念
        # 這裡改為：掃描全盤所有線條的威脅值

        # 簡化實作：利用現有的 evaluate_position 概念
        # 針對盤面上所有 AI 的棋子算攻擊分，所有玩家棋子算防守分

        # 但 evaluate_position 是針對「空位」評估「下這一步」的價值
        # 這裡我們需要一個靜態評估函數 (Static Evaluation Function)

        ai_score = self.evaluate_static(grid, self.ai_piece)
        player_score = self.evaluate_static(grid, self.player_piece)

        return ai_score - (player_score * 1.0)  # 調整防守權重回 1.0，鼓勵進攻

    def get_line_score_cached(self, line, piece):
        """查表或計算線段分數"""
        # line 必須是 tuple 才能當 key
        # key 包含: (line_tuple, piece)
        key = (tuple(line), piece)
        if key in self.score_cache:
            return self.score_cache[key]
        
        score = self._score_line(line, piece)
        self.score_cache[key] = score
        return score

    def evaluate_board_optimized(self, grid):
        """使用快取的評估函數"""
        ai_score = self.evaluate_static_optimized(grid, self.ai_piece)
        player_score = self.evaluate_static_optimized(grid, self.player_piece)
        return ai_score - (player_score * 1.0) # 係數調整

    def evaluate_static_optimized(self, grid, piece):
        """使用快取的全盤掃描"""
        total_score = 0
        
        # 1. 橫向
        for r in range(self.grid_count):
            total_score += self.get_line_score_cached(grid[r], piece)

        # 2. 縱向
        for c in range(self.grid_count):
            col_line = [grid[r][c] for r in range(self.grid_count)]
            total_score += self.get_line_score_cached(col_line, piece)

        # 3. 斜向
        for k in range(-self.grid_count + 5, self.grid_count - 4):
            diag_line = []
            for r in range(self.grid_count):
                c = r - k
                if 0 <= c < self.grid_count:
                    diag_line.append(grid[r][c])
            if diag_line:
                total_score += self.get_line_score_cached(diag_line, piece)

        # 4. 反斜向
        for k in range(4, 2 * self.grid_count - 5):
            diag_line = []
            for r in range(self.grid_count):
                c = k - r
                if 0 <= c < self.grid_count:
                    diag_line.append(grid[r][c])
            if diag_line:
                total_score += self.get_line_score_cached(diag_line, piece)

        # 位置分數
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if grid[r][c] == piece:
                    total_score += self.position_weights[r][c]

        return total_score

    def _score_line(self, line, piece):
        """
        計算單一線段的分數 (支援跳格)
        line: list of integers (0, 1, 2)
        piece: target piece type
        """
        total = 0
        i = 0
        n = len(line)
        while i < n:
            if line[i] == piece:
                count = 1
                jumped = False
                blocked_start = False
                blocked_end = False

                # 檢查起點是否被擋
                if i == 0 or line[i - 1] != 0:
                    # 如果前一格不是空位，就是邊界或對手/自己
                    # 如果是自己，應該在前一次迴圈就被處理了，除非是跳格後的連接
                    # 但這裡我們簡化：只要不是空位就算擋住 (因為如果是同色，代表是連在一起的，應該被視為同一個 pattern)
                    # 不過我們的邏輯是 consume 掉整個 pattern，所以 line[i-1] 不可能是同色 (除非是跳格中間的空位？不，那是 line[i-1]==0)
                    # 所以 line[i-1] 只能是 0, 對手, 或邊界
                    blocked_start = True
                else:
                    blocked_start = False

                # 向後延伸
                j = i + 1
                while j < n:
                    if line[j] == piece:
                        count += 1
                        j += 1
                    elif line[j] == 0:
                        if not jumped:
                            # 試探跳格
                            if j + 1 < n and line[j + 1] == piece:
                                jumped = True
                                count += 1
                                j += 2  # 跳過空位和下一顆棋子
                            else:
                                break  # 空位後沒有棋子，斷了
                        else:
                            break  # 已經跳過一次，不能再跳
                    else:
                        break  # 遇到對手

                # 檢查終點是否被擋
                # j 指向 pattern 結束後的下一格
                if j < n and line[j] == 0:
                    blocked_end = False
                else:
                    blocked_end = True

                # 計算分數
                score = 0
                if count >= 5:
                    score = 10000000
                elif count == 4:
                    if not blocked_start and not blocked_end:
                        score = 100000  # 活四
                    elif not blocked_start or not blocked_end:
                        score = 10000  # 衝四
                elif count == 3:
                    if not blocked_start and not blocked_end:
                        score = 10000  # 活三
                    elif not blocked_start or not blocked_end:
                        score = 100  # 眠三
                elif count == 2:
                    if not blocked_start and not blocked_end:
                        score = 100  # 活二
                    elif not blocked_start or not blocked_end:
                        score = 10  # 眠二

                total += score

                # 更新 i，繼續掃描
                # 從 j 開始 (j 已經指向 pattern 後的第一個位置)
                i = j
            else:
                i += 1
        return total

    def evaluate_static(self, grid, piece):
        """靜態評估某一方在盤面上的優勢 (全盤掃描)"""
        total_score = 0

        # 1. 橫向
        for r in range(self.grid_count):
            total_score += self._score_line(grid[r], piece)

        # 2. 縱向
        for c in range(self.grid_count):
            col_line = [grid[r][c] for r in range(self.grid_count)]
            total_score += self._score_line(col_line, piece)

        # 3. 斜向 (左上-右下)
        # 為了效能，只掃描長度 >= 5 的斜線
        for k in range(-self.grid_count + 5, self.grid_count - 4):
            diag_line = []
            for r in range(self.grid_count):
                c = r - k
                if 0 <= c < self.grid_count:
                    diag_line.append(grid[r][c])
            if diag_line:
                total_score += self._score_line(diag_line, piece)

        # 4. 反斜向 (右上-左下)
        for k in range(4, 2 * self.grid_count - 5):
            diag_line = []
            for r in range(self.grid_count):
                c = k - r
                if 0 <= c < self.grid_count:
                    diag_line.append(grid[r][c])
            if diag_line:
                total_score += self._score_line(diag_line, piece)

        # 額外加上位置分數
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if grid[r][c] == piece:
                    total_score += self.position_weights[r][c]

        return total_score

    def evaluate_position(self, grid, row, col, piece):
        """評估在 (row, col) 下子後的分數 (啟發式排序用)"""
        # 為了保持一致性，我們提取 (row, col) 附近的線段並使用 _score_line 計算
        # 這樣能確保 X_XX 和 XX_X 的分數完全一致

        total_score = 0
        radius = 5  # 掃描半徑，足夠涵蓋 5 連

        # 暫時下子
        original = grid[row][col]
        grid[row][col] = piece

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            # 提取線段
            line = []
            # 從 -radius 到 +radius
            for k in range(-radius, radius + 1):
                r, c = row + k * dr, col + k * dc
                if 0 <= r < self.grid_count and 0 <= c < self.grid_count:
                    line.append(grid[r][c])
                else:
                    line.append(-1)  # 邊界，視為阻擋 (或用對手棋子代替)

            # 將邊界 (-1) 轉換為對手棋子 (3-piece) 或其他非 0 非 piece 的值
            # _score_line 只要不是 piece 且不是 0 就會視為阻擋
            # 所以 -1 是可以的

            total_score += self._score_line(line, piece)

        # 復原
        grid[row][col] = original

        # 檢查是否形成雙重威脅 (這部分邏輯保留或重新實作？)
        # _score_line 回傳的是總分。如果形成雙活三，total_score 會是 20000。
        # 如果形成活四 + 活三，是 110000。
        # 之前的 evaluate_position 有 high_threat_count * 2.0 的加成。
        # 這裡我們可以簡單判斷：如果 total_score 很高，給予額外加成？
        # 或者直接回傳 total_score 即可，因為 Minimax 會處理。
        # 為了啟發式排序，直接回傳分數應該夠了。

        return total_score
