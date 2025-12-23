#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include <limits>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <random>
#include <unordered_map>
#include <vector>

namespace py = pybind11;

// 方向常數：右、下、右下、左下
const int DR[] = {0, 1, 1, 1};
const int DC[] = {1, 0, 1, -1};

// 棋盤設定
const int BOARD_SIZE = 15;
const int REAL_SIZE = 17; // 15 + 2 borders
const int WALL = 3;

class GomokuSolver {
private:
  std::vector<int> grid; // 1D Array with padding (size = REAL_SIZE * REAL_SIZE)
  int grid_size; // Keep for API compat, but internally we use REAL_SIZE logic
  int my_piece;
  int opp_piece;

  inline int get_idx(int r, int c) const {
    return (r + 1) * REAL_SIZE + (c + 1);
  }

  // 位置權重 (參考 ai.py)
  // 為了簡化，這邊先硬編碼一個簡單的中心權重，或稍後從外部傳入
  // 這裡先使用簡單的同心圓權重概念
  std::vector<std::vector<int>> position_weights;

  // Zobrist Hashing
  std::vector<std::vector<std::vector<unsigned long long>>> zobrist_table;
  unsigned long long current_hash;
  unsigned long long turn_hash;

  struct TranspositionEntry {
    int score;
    int depth;
    int flag; // 0: EXACT, 1: LOWERBOUND, 2: UPPERBOUND
  };
  std::unordered_map<unsigned long long, TranspositionEntry>
      transposition_table;

  // Killer Heuristic: [Depth][Slot]
  std::pair<int, int> killer_moves[20][2];

public:
  GomokuSolver() : grid_size(15), my_piece(0), opp_piece(0), current_hash(0) {
    // 1D Grid Init with Wall
    grid.resize(REAL_SIZE * REAL_SIZE, WALL); // Default to WALL
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        grid[get_idx(r, c)] = 0; // Clear playing area
      }
    }

    // 初始化權重表
    position_weights.resize(15, std::vector<int>(15, 0));
    for (int r = 0; r < 15; ++r) {
      for (int c = 0; c < 15; ++c) {
        int dr = abs(r - 7);
        int dc = abs(c - 7);
        int dist = std::max(dr, dc);
        if (dist <= 7)
          position_weights[r][c] = 7 - dist; // 中心 7 分，邊緣 0 分
      }
    }

    // 初始化 Zobrist Table (使用高品質隨機數引擎)
    std::mt19937_64 rng(12345);
    std::uniform_int_distribution<unsigned long long> dist;

    zobrist_table.resize(15, std::vector<std::vector<unsigned long long>>(
                                 15, std::vector<unsigned long long>(2)));
    for (int r = 0; r < 15; ++r)
      for (int c = 0; c < 15; ++c)
        for (int k = 0; k < 2; ++k)
          zobrist_table[r][c][k] = dist(rng);

    // Init Killer Moves
    for (int i = 0; i < 20; ++i) {
      killer_moves[i][0] = {-1, -1};
      killer_moves[i][1] = {-1, -1};
    }
  }

  void store_killer_move(int depth, int r, int c) {
    if (depth >= 20 || depth < 0)
      return;
    // If already present, don't duplicate
    if (killer_moves[depth][0].first == r && killer_moves[depth][0].second == c)
      return;
    if (killer_moves[depth][1].first == r && killer_moves[depth][1].second == c)
      return;

    // Shift: [0] -> [1], new -> [0]
    killer_moves[depth][1] = killer_moves[depth][0];
    killer_moves[depth][0] = {r, c};
  }

  // 計算單一線段分數
  // line: 棋子序列 (0, 1, 2)
  // piece: 目標棋子
  // 計算單一線段分數 (1D Array Zero-copy Version)
  // 使用 WALL Sentinel，不需要傳入長度
  int score_line_1d(int start_idx, int step, int piece) {
    int total = 0;
    int curr = start_idx;

    // 預先抓取第一個值
    int val = grid[curr];

    while (val != WALL) {
      if (val == piece) {
        int count = 1;
        bool jumped = false;
        bool blocked_start = false;
        bool blocked_end = false;

        // 檢查起點 (往回看一步)
        int prev = grid[curr - step];
        if (prev != 0 && prev != piece) { // WALL or Opponent
          blocked_start = true;
          // 注意：如果 prev 是 piece，表示我們應該在上一次迴圈就處理了
          // 這裡的邏輯是單向掃描，如果連續，我們會一次處理完。
          // 保險起見Check:
          blocked_start = (prev != 0);
        } else {
          blocked_start = false;
        }

        // 向後延伸
        int next_idx = curr + step;
        int next_val = grid[next_idx];

        while (next_val == piece || (next_val == 0 && !jumped)) {
          if (next_val == piece) {
            count++;
            next_idx += step;
            next_val = grid[next_idx];
          } else { // 0
            // 試探跳格
            // 檢查 next_next
            int nn_idx = next_idx + step;
            int nn_val = grid[nn_idx];
            if (nn_val == piece) {
              jumped = true;
              count++;
              next_idx = nn_idx + step; // 跳過空位和下一子
              next_val = grid[next_idx];
            } else {
              break; // 空位後沒連，斷了
            }
          }
        }

        // 檢查終點
        // next_val 是 loop 結束時的值 (0, WALL, or Opponent)
        if (next_val == 0) {
          blocked_end = false;
        } else {
          blocked_end = true; // WALL or Opponent
        }

        // 計算分數
        int score = 0;
        if (count >= 5) {
          if (!jumped)
            score = 20000000;
          else
            score = 200000;
        } else if (count == 4) {
          if (!blocked_start && !blocked_end)
            score = 200000;
          else if (!blocked_start || !blocked_end) {
            score = 25000;
            if (!jumped)
              score += 5000;
          }
        } else if (count == 3) {
          if (!blocked_start && !blocked_end)
            score = 10000;
          else if (!blocked_start || !blocked_end)
            score = 2500;
        } else if (count == 2) {
          if (!blocked_start && !blocked_end)
            score = 500;
          else if (!blocked_start || !blocked_end)
            score = 100;
        }

        total += score;
        curr = next_idx; // 更新 curr 到 pattern 之後
        val = next_val;  // 更新 val
      } else {
        curr += step;
        val = grid[curr];
      }
    }
    return total;
  }

  // 全盤靜態評估 (1D Array Optimized)
  int evaluate_board(int current_player_piece) {
    int p1_score = 0;
    int p2_score = 0;

    // 1. 橫向 (Rows)
    // Row 0 to 14. Start index: get_idx(r, 0). Step: 1
    for (int r = 0; r < BOARD_SIZE; ++r) {
      int start = get_idx(r, 0);
      p1_score += score_line_1d(start, 1, 1);
      p2_score += score_line_1d(start, 1, 2);
    }

    // 2. 縱向 (Cols)
    // Col 0 to 14. Start index: get_idx(0, c). Step: REAL_SIZE
    for (int c = 0; c < BOARD_SIZE; ++c) {
      int start = get_idx(0, c);
      p1_score += score_line_1d(start, REAL_SIZE, 1);
      p2_score += score_line_1d(start, REAL_SIZE, 2);
    }

    // 3. 右下斜向 (Main Diag)
    // Step: REAL_SIZE + 1
    // Top Row: (0, 0) to (0, 10)
    for (int c = 0; c <= BOARD_SIZE - 5; ++c) {
      int start = get_idx(0, c);
      p1_score += score_line_1d(start, REAL_SIZE + 1, 1);
      p2_score += score_line_1d(start, REAL_SIZE + 1, 2);
    }
    // Left Col: (1, 0) to (10, 0)
    for (int r = 1; r <= BOARD_SIZE - 5; ++r) {
      int start = get_idx(r, 0);
      p1_score += score_line_1d(start, REAL_SIZE + 1, 1);
      p2_score += score_line_1d(start, REAL_SIZE + 1, 2);
    }

    // 4. 左下斜向 (Anti Diag)
    // Step: REAL_SIZE - 1
    // Top Row: (0, 4) to (0, 14)
    for (int c = 4; c < BOARD_SIZE; ++c) {
      int start = get_idx(0, c);
      p1_score += score_line_1d(start, REAL_SIZE - 1, 1);
      p2_score += score_line_1d(start, REAL_SIZE - 1, 2);
    }
    // Right Col: (1, 14) to (10, 14) (Wait, col index is 14)
    for (int r = 1; r <= BOARD_SIZE - 5; ++r) {
      int start = get_idx(r, BOARD_SIZE - 1);
      p1_score += score_line_1d(start, REAL_SIZE - 1, 1);
      p2_score += score_line_1d(start, REAL_SIZE - 1, 2);
    }

    // 位置權重
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        int idx = get_idx(r, c);
        int piece = grid[idx];
        if (piece == 1)
          p1_score += position_weights[r][c];
        else if (piece == 2)
          p2_score += position_weights[r][c];
      }
    }

    if (current_player_piece == 1) {
      return p1_score - p2_score;
    } else {
      return p2_score - p1_score;
    }
  }

  // 取得候選步並排序 - 改良版：考慮攻防 (Attack + Defense)
  // 取得候選步並排序 - 改良版：考慮攻防 (Attack + Defense)
  std::vector<std::pair<int, int>> get_sorted_candidates(int current_piece,
                                                         int depth = 0) {
    std::vector<std::pair<int, int>> candidates;

    // 0. Killer Moves (Highest Priority)
    // Use 1D visited array
    std::vector<bool> visited(REAL_SIZE * REAL_SIZE, false);

    if (depth < 20) {
      for (int k = 0; k < 2; ++k) {
        int r = killer_moves[depth][k].first;
        int c = killer_moves[depth][k].second;
        if (r != -1) {
          int idx = get_idx(r, c);
          if (grid[idx] == 0) {
            candidates.push_back({r, c});
            visited[idx] = true;
          }
        }
      }
    }

    // 使用 long long 避免溢位
    std::vector<std::pair<std::pair<int, int>, long long>> scored_candidates;

    int opponent_piece = (current_piece == 1) ? 2 : 1;

    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        int idx = get_idx(r, c);
        // Only check if existing piece is nearby (Optimization?)
        // The original logic iterated ALL existing pieces, then checked
        // neighbors. Here we iterate all squares. If square has piece, check
        // neighbors.
        if (grid[idx] != 0) {
          for (int dr = -2; dr <= 2; ++dr) {
            for (int dc = -2; dc <= 2; ++dc) {
              int nr = r + dr;
              int nc = c + dc;
              // Check bounds (playing area 0-14)
              if (nr >= 0 && nr < BOARD_SIZE && nc >= 0 && nc < BOARD_SIZE) {
                int n_idx = get_idx(nr, nc);
                if (grid[n_idx] == 0 && !visited[n_idx]) {
                  visited[n_idx] = true;

                  // 1. 進攻分數 (Attack Score)
                  grid[n_idx] = current_piece;
                  long long attack_score = evaluate_board(current_piece);

                  // 2. 防守分數 (Defense Score)
                  grid[n_idx] = opponent_piece; // 模擬對手下這裡
                  long long defense_score = evaluate_board(opponent_piece);

                  // 還原
                  grid[n_idx] = 0;

                  // 總分：兼顧攻防 (Attack + Defense)
                  long long total_score = attack_score + defense_score;

                  scored_candidates.push_back({{nr, nc}, total_score});
                }
              }
            }
          }
        }
      }
    }

    // 排序：分數高的在前
    std::sort(scored_candidates.begin(), scored_candidates.end(),
              [](const auto &a, const auto &b) { return a.second > b.second; });

    // 如果沒有候選步 (盤面只有中心點有子，或其他極端狀況)，至少回傳空位
    if (scored_candidates.empty()) {
      bool center_empty = (grid[get_idx(7, 7)] == 0);
      if (candidates.empty() &&
          center_empty) { // Check if killer moved covered it
        candidates.push_back({7, 7});
      }
    } else {
      // 限制候選步數量，避免分支過多 (Beam Search 概念)
      int limit = std::min((int)scored_candidates.size(), 30);
      for (int i = 0; i < limit; ++i) {
        candidates.push_back(scored_candidates[i].first);
      }
    }

    return candidates;
  }

  bool is_timeout(std::clock_t start_clock, double time_limit,
                  int &nodes_checked) {
    nodes_checked++;
    if (time_limit <= 0)
      return false;

    if (nodes_checked % 2000 == 0) {
      double elapsed = (double)(std::clock() - start_clock) / CLOCKS_PER_SEC;
      if (elapsed >= time_limit)
        return true;
    }
    return false;
  }

  // Minimax with Time Check
  // 回傳 pair<score, is_aborted>
  // Minimax with Time Check
  // 回傳 pair<score, is_aborted>
  std::pair<int, bool> minimax_with_time(int depth, int alpha, int beta,
                                         bool maximizing_player,
                                         std::clock_t start_clock,
                                         double time_limit,
                                         int &nodes_checked) {

    // 檢查超時
    if (is_timeout(start_clock, time_limit, nodes_checked)) {
      return {0, true}; // Abort
    }

    // Transposition Table Lookup
    if (transposition_table.count(current_hash)) {
      const auto &entry = transposition_table[current_hash];
      if (entry.depth >= depth) {
        if (entry.flag == 0)
          return {entry.score, false};
        if (entry.flag == 1 && entry.score >= beta)
          return {entry.score, false}; // Lowerbound cut
        if (entry.flag == 2 && entry.score <= alpha)
          return {entry.score, false}; // Upperbound cut
      }
    }

    if (depth == 0) {
      return {evaluate_board(my_piece), false};
    }

    int current_piece = maximizing_player ? my_piece : opp_piece;
    auto candidates = get_sorted_candidates(current_piece, depth);

    if (candidates.empty()) {
      return {evaluate_board(my_piece), false};
    }

    int best_val = maximizing_player ? std::numeric_limits<int>::min()
                                     : std::numeric_limits<int>::max();

    // Store original alpha for TT flag determination
    int original_alpha = alpha;

    if (maximizing_player) {
      for (const auto &move : candidates) {
        int r = move.first;
        int c = move.second;
        int idx = get_idx(r, c);

        grid[idx] = my_piece;
        unsigned long long diff = zobrist_table[r][c][my_piece == 1 ? 0 : 1];
        current_hash ^= diff;

        std::pair<int, bool> result =
            minimax_with_time(depth - 1, alpha, beta, false, start_clock,
                              time_limit, nodes_checked);

        current_hash ^= diff;
        grid[idx] = 0;

        if (result.second)
          return {0, true}; // Propagate abort

        int eval = result.first;
        best_val = std::max(best_val, eval);
        alpha = std::max(alpha, eval);
        if (beta <= alpha) {
          store_killer_move(depth, r, c);
          break;
        }
      }
    } else {
      for (const auto &move : candidates) {
        int r = move.first;
        int c = move.second;
        int idx = get_idx(r, c);

        grid[idx] = opp_piece;
        unsigned long long diff = zobrist_table[r][c][opp_piece == 1 ? 0 : 1];
        current_hash ^= diff;

        std::pair<int, bool> result =
            minimax_with_time(depth - 1, alpha, beta, true, start_clock,
                              time_limit, nodes_checked);

        current_hash ^= diff;
        grid[idx] = 0;

        if (result.second)
          return {0, true}; // Propagate abort

        int eval = result.first;
        best_val = std::min(best_val, eval);
        beta = std::min(beta, eval);
        if (beta <= alpha) {
          store_killer_move(depth, r, c);
          break;
        }
      }
    }

    // Store in Transposition Table
    TranspositionEntry entry;
    entry.score = best_val;
    entry.depth = depth;
    if (best_val <= original_alpha)
      entry.flag = 2; // Upperbound
    else if (best_val >= beta)
      entry.flag = 1; // Lowerbound
    else
      entry.flag = 0; // Exact

    transposition_table[current_hash] = entry;

    return {best_val, false};
  }

  // 檢查是否連成 N 子 (simple check)
  // 檢查是否連成 N 子 (1D Array
  // Optimized)
  bool check_consecutive(int r, int c, int piece, int target) {
    int idx = get_idx(r, c);
    if (grid[idx] != piece)
      return false;

    // Directions: Right (+1), Down
    // (+17), MainDiag (+18), AntiDiag
    // (+16)
    const int STEPS[] = {1, REAL_SIZE, REAL_SIZE + 1, REAL_SIZE - 1};

    for (int i = 0; i < 4; ++i) {
      int count = 1;
      int step = STEPS[i];

      // Positive direction
      int curr = idx + step;
      while (grid[curr] == piece) {
        count++;
        curr += step;
      }

      // Negative direction
      curr = idx - step;
      while (grid[curr] == piece) {
        count++;
        curr -= step;
      }

      if (count >= target)
        return true;
    }
    return false;
  }

  // Find immediate winning move (4 -> 5)
  // Find immediate winning move (4 -> 5)
  bool find_winning_move(int piece, int &wr, int &wc) {
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        int idx = get_idx(r, c);
        if (grid[idx] == 0) {
          bool near = false;
          // Simple neighbor check
          const int D[] = {1,
                           -1,
                           REAL_SIZE,
                           -REAL_SIZE,
                           REAL_SIZE + 1,
                           -(REAL_SIZE + 1),
                           REAL_SIZE - 1,
                           -(REAL_SIZE - 1)};
          for (int k = 0; k < 8; ++k) {
            int val = grid[idx + D[k]];
            if (val == 1 || val == 2) {
              near = true;
              break;
            }
          }

          if (!near && (r != 7 || c != 7))
            continue;

          grid[idx] = piece;
          if (check_consecutive(r, c, piece, 5)) {
            grid[idx] = 0;
            wr = r;
            wc = c;
            return true;
          }
          grid[idx] = 0;
        }
      }
    }
    return false;
  }

  // VCF - AND/OR Tree Search (1D
  // Optimized)
  bool solve_vcf(int turn_piece, int depth, int max_depth,
                 std::vector<std::pair<int, int>> &path) {
    if (depth >= max_depth)
      return false;

    // --- 1. OR Node (Attacker) ---
    // Optimization: Get high score moves
    auto candidates = get_sorted_candidates(turn_piece,
                                            0); // Depth 0 for VCF
                                                // candidates

    for (const auto &move : candidates) {
      int r = move.first;
      int c = move.second;
      int idx = get_idx(r, c);

      grid[idx] = turn_piece;

      // Check Win (5)
      if (check_consecutive(r, c, turn_piece, 5)) {
        path.push_back({r, c});
        grid[idx] = 0;
        return true;
      }

      // Check Four (4) - must be created
      if (check_consecutive(r, c, turn_piece, 4)) {

        // --- 2. AND Node (Defender) ---
        int dwr, dwc;
        grid[idx] = 0; // Temp restore for search

        // Check if opponent can win
        // immediately (4->5) logic If
        // opponent has 4, they win.
        int opp_piece = (turn_piece == 1) ? 2 : 1;
        grid[idx] = turn_piece; // Put my piece
                                // back

        if (find_winning_move(opp_piece, dwr, dwc)) {
          grid[idx] = 0;
          continue; // Opponent wins,
                    // this move fails
        }

        // Opponent must block MY threat.
        // Find all spots that make ME
        // win next
        std::vector<std::pair<int, int>> blocks;

        for (int i = 0; i < BOARD_SIZE; ++i) {
          for (int j = 0; j < BOARD_SIZE; ++j) {
            int block_idx = get_idx(i, j);
            if (grid[block_idx] == 0) {
              grid[block_idx] = turn_piece;
              if (check_consecutive(i, j, turn_piece, 5)) {
                blocks.push_back({i, j});
              }
              grid[block_idx] = 0;
            }
          }
        }

        if (blocks.empty()) {
          grid[idx] = 0;
          continue;
        }

        bool all_blocks_defeated = true;

        // Opponent tries ALL blocks
        for (const auto &block : blocks) {
          int br = block.first;
          int bc = block.second;
          int b_idx = get_idx(br, bc);

          grid[b_idx] = opp_piece; // Opponent
                                   // blocks

          // Recursive check: Can I still
          // win?
          std::vector<std::pair<int, int>> sub_path;
          if (!solve_vcf(turn_piece, depth + 1, max_depth, sub_path)) {
            all_blocks_defeated = false;
            grid[b_idx] = 0;
            break; // If any block stops
                   // me, this move fails
          }

          grid[b_idx] = 0; // Restore
        }

        if (all_blocks_defeated) {
          path.push_back({r, c});
          grid[idx] = 0;
          return true;
        }
      }

      grid[idx] = 0;
    }

    return false;
  }

  std::pair<int, int> get_best_move(const std::vector<std::vector<int>> &board,
                                    int current_player,
                                    double time_limit = -1.0) {

    // Convert 2D board to 1D
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        grid[get_idx(r, c)] = board[r][c];
      }
    }

    this->my_piece = current_player;
    this->opp_piece = (current_player == 1) ? 2 : 1;

    // 清空 Transposition Table
    transposition_table.clear();

    // 計算初始 Hash
    current_hash = 0;
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        int idx = get_idx(r, c);
        if (grid[idx] == 1)
          current_hash ^= zobrist_table[r][c][0];
        else if (grid[idx] == 2)
          current_hash ^= zobrist_table[r][c][1];
      }
    }

    // 1. 直取獲勝 (Check Win) - Depth 0
    int wr, wc;
    if (find_winning_move(my_piece, wr, wc)) {
      return {wr, wc};
    }

    // 2. 也是必防 (Block Opponent Win)
    if (find_winning_move(opp_piece, wr, wc)) {
      return {wr, wc};
    }

    // 3. VCF Logic
    std::vector<std::pair<int, int>> vcf_path;
    if (solve_vcf(my_piece, 0, 10, vcf_path)) {
      if (!vcf_path.empty()) {
        auto best = vcf_path.back();
        return best;
      }
    }

    // 4. Minimax Search
    int best_score = std::numeric_limits<int>::min();
    std::pair<int, int> best_move = {-1, -1};
    int alpha = std::numeric_limits<int>::min();
    int beta = std::numeric_limits<int>::max();
    int nodes_checked = 0;
    std::clock_t start_clock = std::clock();

    // Re-implement root search to get
    // move
    auto candidates = get_sorted_candidates(my_piece, 0);
    if (candidates.empty())
      return {7, 7};

    best_move = candidates[0];

    // Iterative Deepening: 2, 4, 5, 6, 7
    const std::vector<int> depths = {2, 4, 5, 6, 7};
    for (int depth : depths) {
      if (time_limit > 0 &&
          (double)(std::clock() - start_clock) / CLOCKS_PER_SEC >= time_limit)
        break;

      int d_score = std::numeric_limits<int>::min();
      std::pair<int, int> d_move = candidates[0];
      int d_alpha = std::numeric_limits<int>::min();
      int d_beta = std::numeric_limits<int>::max();

      bool aborted = false;

      for (const auto &move : candidates) {
        int r = move.first;
        int c = move.second;
        int idx = get_idx(r, c);

        grid[idx] = my_piece;
        unsigned long long diff = zobrist_table[r][c][my_piece == 1 ? 0 : 1];
        current_hash ^= diff;

        auto res = minimax_with_time(depth - 1, d_alpha, d_beta, false,
                                     start_clock, time_limit, nodes_checked);

        current_hash ^= diff;
        grid[idx] = 0;

        if (res.second) {
          aborted = true;
          break;
        }

        if (res.first > d_score) {
          d_score = res.first;
          d_move = move;
        }
        d_alpha = std::max(d_alpha, d_score);
      }

      if (!aborted) {
        best_move = d_move;
        best_score = d_score;
        std::cout << "[CPP] Depth " << depth << " Best: " << best_move.first
                  << "," << best_move.second << " Score: " << best_score
                  << " Nodes: " << nodes_checked << std::endl;
      } else {
        break;
      }
    }

    // Output stats
    std::cout << "[CPP] Total Nodes: " << nodes_checked << std::endl;
    double elapsed = (double)(std::clock() - start_clock) / CLOCKS_PER_SEC;
    std::cout << "[CPP] Time: " << elapsed << "s" << std::endl;
    if (elapsed > 0)
      std::cout << "[CPP] NPS: " << (long long)(nodes_checked / elapsed)
                << std::endl;

    return best_move;
  }

  // Test helpers for Binding
  long long evaluate_board_for_test(const std::vector<std::vector<int>> &board,
                                    int player) {
    // populate 1D grid from 2D board
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        grid[get_idx(r, c)] = board[r][c];
      }
    }
    this->my_piece = player;
    this->opp_piece = (player == 1) ? 2 : 1;
    return evaluate_board(player);
  }

  std::vector<std::pair<int, int>>
  get_scored_candidates_test(const std::vector<std::vector<int>> &board,
                             int player) {
    // populate 1D grid from 2D board
    for (int r = 0; r < BOARD_SIZE; ++r) {
      for (int c = 0; c < BOARD_SIZE; ++c) {
        grid[get_idx(r, c)] = board[r][c];
      }
    }
    this->my_piece = player;
    this->opp_piece = (player == 1) ? 2 : 1;
    return get_sorted_candidates(player, 0);
  }

  // Helper for debug/test: Expose grid
  // set void set_board(...)? No need.
};
PYBIND11_MODULE(gomoku_ai, m) {
  m.doc() = "Gomoku AI implemented in C++";
  py::class_<GomokuSolver>(m, "GomokuSolver")
      .def(py::init<>())
      .def("get_best_move", &GomokuSolver::get_best_move, py::arg("board"),
           py::arg("current_player"), py::arg("time_limit") = -1.0)
      .def("evaluate_board_for_test", &GomokuSolver::evaluate_board_for_test)
      .def("get_scored_candidates_test",
           &GomokuSolver::get_scored_candidates_test);
}
