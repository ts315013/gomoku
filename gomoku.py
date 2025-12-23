import pygame
import sys
import os
import random
import settings
from board import Board
from ui import Button
from ai import GomokuAI
import json
from datetime import datetime
import threading
import copy
import ctypes
import time

# --- 告訴 Windows 不要縮放視窗 ---
try:
    ctypes.windll.user32.SetProcessDPIAware()
except AttributeError:
    pass
# --------------------------------


def get_font(size):
    font_path = "font.ttc"
    if os.path.exists(font_path):
        try:
            return pygame.font.Font(font_path, size)
        except Exception as e:
            print(f"字型載入失敗: {e}")
            return pygame.font.SysFont("arial", size)
    else:
        print(f"警告：找不到 {font_path}，請確認字型檔已放入資料夾。")
        return pygame.font.SysFont("arial", size)


class GomokuGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
        pygame.display.set_caption(settings.CAPTION)
        self.clock = pygame.time.Clock()
        self.running = True

        # 狀態
        self.state = "MENU"

        self.ai_level = 0
        self.board = Board(settings.BOARD_PANEL_WIDTH, settings.HEIGHT)
        self.ai = GomokuAI()

        self.current_player = 1
        self.winner = 0
        self.player_color = 1
        self.ai_color = 2
        self.toss_message = "點擊按鈕擲硬幣"

        # 棋譜紀錄
        self.move_history = []
        self.history_scroll_index = 0
        
        # 時間限制
        self.time_limit = -1 # -1: 無限制, 5: 5秒, 8: 8秒

        # 回放功能變數
        self.replay_moves_data = []
        self.is_replaying = False
        self.last_replay_time = 0
        self.replay_step_index = 0

        # AI 思考執行緒變數
        self.ai_thinking = False
        self.ai_thread = None
        self.ai_move_result = None

        # 列表顯示設定
        self.font_list = get_font(24)
        self.line_height = 30
        available_list_height = settings.HEIGHT - 150 - 70
        self.max_list_lines = available_list_height // self.line_height

        self.font_large = get_font(48)
        self.font_small = get_font(32)
        self.font_tiny = get_font(24)
        self.font_winner = get_font(80)

        # 按鈕元件
        self.history_file_buttons = []
        self.btn_history_back = None
        self.current_game_buttons = []

        self.create_menu_ui()
        self.create_difficulty_ui()
        self.create_cointoss_ui()
        self.create_timelimit_ui()
        self.create_history_ui()

    def create_menu_ui(self):
        cx, cy = settings.WIDTH // 2, settings.HEIGHT // 2
        w, h = 400, 150
        gap = 20
        btn_pvp = Button(
            cx - w - gap, cy - h - gap, w, h, "雙人對戰", self.font_large, "START_PVP"
        )
        btn_pve = Button(
            cx + gap, cy - h - gap, w, h, "電腦對戰", self.font_large, "GOTO_DIFFICULTY"
        )
        btn_history = Button(
            cx - w - gap, cy + gap, w, h, "棋譜回憶", self.font_large, "HISTORY"
        )
        btn_quit = Button(cx + gap, cy + gap, w, h, "關閉遊戲", self.font_large, "QUIT")
        self.menu_buttons = [btn_pvp, btn_pve, btn_history, btn_quit]

    def create_difficulty_ui(self):
        cx = settings.WIDTH // 2
        start_y = 280  # 調整起始高度
        w, h = 400, 100
        gap = 30

        btn_easy = Button(
            cx - w // 2, start_y, w, h, "初級", self.font_large, "DIFF_EASY"
        )
        btn_medium = Button(
            cx - w // 2, start_y + h + gap, w, h, "中級", self.font_large, "DIFF_MEDIUM"
        )
        # [修正] 只保留一個高級按鈕
        btn_hard = Button(
            cx - w // 2,
            start_y + (h + gap) * 2,
            w,
            h,
            "高級",
            self.font_large,
            "DIFF_HARD",
        )
        
        btn_ultimate = Button(
            cx - w // 2,
            start_y + (h + gap) * 3,
            w,
            h,
            "終極",
            self.font_large,
            "DIFF_ULTIMATE",
        )

        btn_back = Button(
            cx - w // 2,
            start_y + (h + gap) * 4 + 20,
            w,
            h,
            "返回",
            self.font_large,
            "BACK_TO_MENU",
        )

        self.difficulty_buttons = [btn_easy, btn_medium, btn_hard, btn_ultimate, btn_back]

    def create_timelimit_ui(self):
        cx = settings.WIDTH // 2
        start_y = 200
        w, h = 400, 100
        gap = 30
        
        btn_5s = Button(cx - w//2, start_y, w, h, "5 秒限制", self.font_large, "TIME_5S")
        btn_8s = Button(cx - w//2, start_y + h + gap, w, h, "8 秒限制", self.font_large, "TIME_8S")
        btn_ul = Button(cx - w//2, start_y + (h + gap)*2, w, h, "30秒限制", self.font_large, "TIME_UNLIMITED")
        
        self.timelimit_buttons = [btn_5s, btn_8s, btn_ul]

    def create_cointoss_ui(self):
        cx = settings.WIDTH // 2
        cy = settings.HEIGHT // 2
        w, h = 300, 80
        self.btn_toss = Button(
            cx - w // 2, cy + 50, w, h, "擲硬幣", self.font_large, "TOSS_COIN"
        )
        self.btn_start_game = Button(
            cx - w // 2, cy + 150, w, h, "開始遊戲", self.font_large, "START_PVE_GAME"
        )
        self.cointoss_buttons = [self.btn_toss]

    def create_history_ui(self):
        cx = settings.WIDTH // 2
        self.btn_history_back = Button(
            cx - 100,
            settings.HEIGHT - 150,
            200,
            80,
            "返回選單",
            self.font_large,
            "BACK_TO_MENU",
        )

    def refresh_history_files(self):
        self.history_ui_items = []
        if not os.path.exists("saves"):
            return

        files = [f for f in os.listdir("saves") if f.endswith(".json")]
        files.sort(reverse=True)
        display_files = files[:6]

        cx = settings.WIDTH // 2
        start_y = 150
        file_w, h = 600, 80
        del_w = 100
        gap = 20

        for i, filename in enumerate(display_files):
            display_name = filename.replace(".json", "")
            y = start_y + i * (h + gap)
            btn_file = Button(
                cx - (file_w + del_w + 10) // 2,
                y,
                file_w,
                h,
                display_name,
                self.font_small,
                filename,
            )
            btn_del = Button(
                btn_file.rect.right + 10, y, del_w, h, "刪除", self.font_small, filename
            )
            self.history_ui_items.append((btn_file, btn_del))

    def delete_save_file(self, filename):
        filepath = os.path.join("saves", filename)
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                print(f"已刪除存檔: {filename}")
                self.refresh_history_files()
        except Exception as e:
            print(f"刪除失敗: {e}")

    def update_game_buttons(self):
        panel_y = settings.HEIGHT - settings.BOTTOM_PANEL_HEIGHT
        center_y = panel_y + (settings.BOTTOM_PANEL_HEIGHT - 60) // 2
        btn_w = 200
        btn_h = 60
        gap = 30

        btn_save = ("儲存棋譜", "SAVE")
        btn_restart = ("重新開始", "RESTART")
        btn_change_diff = ("更換對手", "CHANGE_OPP")
        btn_retoss = ("重新擲幣", "RETOSS")
        btn_menu = ("返回選單", "BACK")

        if self.is_replaying:
            btn_replay_toggle = ("暫停回放", "PAUSE_REPLAY")
        else:
            btn_replay_toggle = ("開始回放", "PLAY_REPLAY")

        btn_select_file = ("重選棋譜", "SELECT_FILE")

        buttons_def = []

        if self.state == "GAME_REVIEW":
            buttons_def = [btn_replay_toggle, btn_select_file, btn_menu]

        elif self.state == "GAME_PVP":
            if self.winner == 0:
                buttons_def = [btn_restart, btn_menu]
            else:
                buttons_def = [btn_save, btn_restart, btn_menu]

        elif self.state == "GAME_PVE":
            if self.winner == 0:
                buttons_def = [btn_change_diff, btn_retoss, btn_restart, btn_menu]
            else:
                buttons_def = [
                    btn_save,
                    btn_change_diff,
                    btn_retoss,
                    btn_restart,
                    btn_menu,
                ]

        count = len(buttons_def)
        total_w = (count * btn_w) + ((count - 1) * gap)
        start_x = (settings.BOARD_PANEL_WIDTH - total_w) // 2

        self.current_game_buttons = []
        for i, (text, code) in enumerate(buttons_def):
            x = start_x + i * (btn_w + gap)
            btn = Button(x, center_y, btn_w, btn_h, text, self.font_small, code)
            self.current_game_buttons.append(btn)

    def record_move(self, row, col, player, elapsed=None):
        step_num = len(self.move_history) + 1
        color_name = "黑" if player == 1 else "白"
        role = "玩家"
        if self.state == "GAME_PVE":
            if player == self.ai_color:
                role = "電腦"
            else:
                role = "玩家"
        elif self.state == "GAME_REVIEW":
            pass
        else:
            role = f"P{player}"

        text = f"{step_num}. {role}({color_name}) {row},{col}"
        if elapsed is not None:
            text += f" ({elapsed:.2f}s)"

        self.move_history.append(text)
        if len(self.move_history) > self.max_list_lines:
            self.history_scroll_index = len(self.move_history) - self.max_list_lines
        else:
            self.history_scroll_index = 0

    def run(self):
        while self.running:
            if (
                self.state == "GAME_PVE"
                and self.current_player == self.ai_color
                and self.winner == 0
                and not self.ai_thinking
            ):
                self.start_ai_move()

            if self.state == "GAME_PVE" and self.ai_thinking:
                self.check_ai_result()

            if self.state == "GAME_REVIEW" and self.is_replaying:
                self.handle_replay_tick()

            mouse_pos = pygame.mouse.get_pos()
            self.handle_events(mouse_pos)
            self.draw(mouse_pos)
            self.clock.tick(settings.FPS)
        pygame.quit()
        sys.exit()

    def handle_events(self, mouse_pos):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEWHEEL:
                if mouse_pos[0] > settings.BOARD_PANEL_WIDTH:
                    self.history_scroll_index -= event.y
                    if self.history_scroll_index < 0:
                        self.history_scroll_index = 0
                    max_idx = max(0, len(self.move_history) - self.max_list_lines)
                    if self.history_scroll_index > max_idx:
                        self.history_scroll_index = max_idx

            elif event.type == pygame.KEYDOWN:
                if self.state == "MENU_COIN_TOSS":
                    if event.key == pygame.K_F7:
                        # F7: 玩家先手
                        self.toss_message = "(F7) 玩家先手 (執黑)"
                        self.player_color = 1
                        self.ai_color = 2
                        self.cointoss_buttons = [self.btn_start_game]
                    elif event.key == pygame.K_F8:
                        # F8: 電腦先手
                        self.toss_message = "(F8) 電腦先手 (執黑)"
                        self.player_color = 2
                        self.ai_color = 1
                        self.cointoss_buttons = [self.btn_start_game]

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.state == "MENU":
                        self.handle_menu_click(mouse_pos)
                    elif self.state == "MENU_DIFFICULTY":
                        self.handle_difficulty_click(mouse_pos)
                    elif self.state == "MENU_COIN_TOSS":
                        self.handle_cointoss_click(mouse_pos)
                    elif self.state == "MENU_HISTORY":
                        self.handle_history_click(mouse_pos)
                    elif self.state == "MENU_TIMELIMIT":
                        self.handle_timelimit_click(mouse_pos)
                    elif self.state in ["GAME_PVP", "GAME_PVE", "GAME_REVIEW"]:
                        if (
                            self.state == "GAME_PVE"
                            and self.current_player == self.ai_color
                            and self.winner == 0
                        ):
                            continue
                        self.handle_game_click(mouse_pos)

    def start_ai_move(self):
        """啟動 AI 思考執行緒"""
        self.ai_thinking = True
        self.ai_move_result = None
        
        # 啟動執行緒
        self.ai_thread = threading.Thread(target=self.run_ai_calculation)
        self.ai_thread.daemon = True # 設定為 Daemon，程式關閉時自動結束
        self.ai_thread.start()

    def run_ai_calculation(self):
        """AI 思考邏輯 (在 Thread 中執行)"""
        # 模擬一點延遲讓動畫跑一下 (非必須，但體驗較好)
        pygame.time.delay(500)
        # [修正] 傳入 grid 的深拷貝，避免 AI 運算時汙染畫面上的棋盤 (導致閃爍)
        grid_copy = copy.deepcopy(self.board.grid)
        
        start_time = time.time()
        move = self.ai.get_move(grid_copy, self.ai_level, self.time_limit)
        end_time = time.time()
        
        self.ai_move_result = (move, end_time - start_time)

    def check_ai_result(self):
        """檢查 AI 執行緒是否完成"""
        if self.ai_thread and not self.ai_thread.is_alive():
            # 執行緒結束，取得結果
            self.ai_thinking = False
            self.ai_thread = None
            
            result = self.ai_move_result
            if result:
                move, elapsed = result
                if move:
                    r, c = move
                    self.board.grid[r][c] = self.ai_color
                    self.record_move(r, c, self.ai_color, elapsed)

                if self.board.check_win(r, c, self.ai_color):
                    self.winner = self.ai_color
                    self.update_game_buttons()
                elif self.board.is_full():
                    self.winner = 3
                    self.update_game_buttons()
                else:
                    self.current_player = 3 - self.ai_color

    def handle_replay_tick(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_replay_time > 2000:
            self.last_replay_time = current_time

            if self.replay_step_index < len(self.replay_moves_data):
                r, c, color, log_text = self.replay_moves_data[self.replay_step_index]
                self.board.grid[r][c] = color
                self.move_history.append(log_text)
                if len(self.move_history) > self.max_list_lines:
                    self.history_scroll_index = (
                        len(self.move_history) - self.max_list_lines
                    )
                self.replay_step_index += 1
            else:
                self.is_replaying = False
                self.update_game_buttons()
                print("回放結束")

    def start_replay(self):
        self.board.clear()
        self.move_history = []
        self.history_scroll_index = 0
        self.is_replaying = True
        self.replay_step_index = 0
        self.last_replay_time = pygame.time.get_ticks()
        self.update_game_buttons()

        if len(self.replay_moves_data) > 0:
            r, c, color, log_text = self.replay_moves_data[0]
            self.board.grid[r][c] = color
            self.move_history.append(log_text)
            self.replay_step_index = 1

    def handle_menu_click(self, mouse_pos):
        for btn in self.menu_buttons:
            if btn.is_clicked(mouse_pos):
                if btn.action_code == "START_PVP":
                    self.start_game_pvp()
                elif btn.action_code == "GOTO_DIFFICULTY":
                    self.state = "MENU_DIFFICULTY"
                elif btn.action_code == "HISTORY":
                    self.refresh_history_files()
                    self.state = "MENU_HISTORY"
                elif btn.action_code == "QUIT":
                    self.running = False

    def handle_difficulty_click(self, mouse_pos):
        for btn in self.difficulty_buttons:
            if btn.is_clicked(mouse_pos):
                if btn.action_code == "BACK_TO_MENU":
                    self.state = "MENU"
                    return

                if btn.action_code == "DIFF_EASY":
                    self.ai_level = 1
                elif btn.action_code == "DIFF_MEDIUM":
                    self.ai_level = 2
                elif btn.action_code == "DIFF_HARD":
                    self.ai_level = 3
                elif btn.action_code == "DIFF_ULTIMATE":
                    self.ai_level = 4
                
                # 若是終極，進入時間選擇
                if self.ai_level == 4:
                    self.state = "MENU_TIMELIMIT"
                else:
                    self.time_limit = -1 # 其他難度暫無限制
                    self.state = "MENU_COIN_TOSS"
                    self.toss_message = "點擊按鈕擲硬幣決定先後手"
                    self.cointoss_buttons = [self.btn_toss]

    def handle_timelimit_click(self, mouse_pos):
        for btn in self.timelimit_buttons:
            if btn.is_clicked(mouse_pos):
                if btn.action_code == "TIME_5S":
                    self.time_limit = 5.0
                elif btn.action_code == "TIME_8S":
                    self.time_limit = 8.0
                elif btn.action_code == "TIME_UNLIMITED":
                    self.time_limit = 30.0 # 設定隱藏上限 30秒
                
                # 選完時間後，進入擲硬幣
                self.state = "MENU_COIN_TOSS"
                self.toss_message = f"限時: {self.time_limit if self.time_limit > 0 else '無'} 秒\n點擊按鈕擲硬幣決定先後手"
                self.cointoss_buttons = [self.btn_toss]

    def handle_cointoss_click(self, mouse_pos):
        for btn in self.cointoss_buttons:
            if btn.is_clicked(mouse_pos):
                if btn.action_code == "TOSS_COIN":
                    is_player_first = random.choice([True, False])
                    if is_player_first:
                        self.toss_message = "正面：玩家先手 (執黑)"
                        self.player_color = 1
                        self.ai_color = 2
                    else:
                        self.toss_message = "反面：電腦先手 (執黑)"
                        self.player_color = 2
                        self.ai_color = 1
                    self.cointoss_buttons = [self.btn_start_game]
                elif btn.action_code == "START_PVE_GAME":
                    self.start_game_pve()

    def handle_history_click(self, mouse_pos):
        if self.btn_history_back.is_clicked(mouse_pos):
            self.state = "MENU"
            return
        for btn_file, btn_del in self.history_ui_items:
            if btn_file.is_clicked(mouse_pos):
                self.load_game_from_file(btn_file.action_code)
                return

            if btn_del.is_clicked(mouse_pos):
                self.delete_save_file(btn_del.action_code)
                return

    def load_game_from_file(self, filename):
        filepath = os.path.join("saves", filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.state = "GAME_REVIEW"
            self.ai_level = data["ai_level"]
            self.winner = 0

            self.replay_moves_data = []
            self.move_history = []
            self.board.clear()

            for move_str in data["moves"]:
                coords = move_str.split(" ")[-1]
                r, c = map(int, coords.split(","))
                color = 1 if "(黑)" in move_str else 2

                self.board.grid[r][c] = color
                self.move_history.append(move_str)
                self.replay_moves_data.append((r, c, color, move_str))

            if len(self.move_history) > self.max_list_lines:
                self.history_scroll_index = len(self.move_history) - self.max_list_lines
            else:
                self.history_scroll_index = 0

            self.replay_step_index = len(self.replay_moves_data)
            self.is_replaying = False

            self.update_game_buttons()
            print(f"成功載入棋譜: {filename}")

        except Exception as e:
            print(f"讀取失敗: {e}")

    def handle_game_click(self, mouse_pos):
        for btn in self.current_game_buttons:
            if btn.is_clicked(mouse_pos):
                action = btn.action_code

                if action == "SAVE":
                    self.save_game()

                elif action == "RESTART":
                    if self.state == "GAME_PVE":
                        self.start_game_pve()
                    else:
                        self.start_game_pvp()

                elif action == "CHANGE_OPP":
                    self.state = "MENU_DIFFICULTY"

                elif action == "RETOSS":
                    self.state = "MENU_COIN_TOSS"
                    self.board.clear()
                    self.move_history = []
                    self.toss_message = "點擊按鈕擲硬幣決定先後手"
                    self.cointoss_buttons = [self.btn_toss]

                elif action == "PLAY_REPLAY":
                    if self.replay_step_index == len(self.replay_moves_data):
                        self.start_replay()
                    else:
                        self.is_replaying = True
                        self.last_replay_time = pygame.time.get_ticks()
                        self.update_game_buttons()

                elif action == "PAUSE_REPLAY":
                    self.is_replaying = False
                    self.update_game_buttons()

                elif action == "SELECT_FILE":
                    self.is_replaying = False
                    self.refresh_history_files()
                    self.state = "MENU_HISTORY"

                elif action == "BACK":
                    self.is_replaying = False
                    self.state = "MENU"
                return

        if self.state == "GAME_REVIEW":
            return
        if self.winner != 0:
            return

        if (
            mouse_pos[0] < settings.BOARD_PANEL_WIDTH
            and mouse_pos[1] < settings.HEIGHT - settings.BOTTOM_PANEL_HEIGHT
        ):
            success, r, c = self.board.handle_click(
                mouse_pos[0], mouse_pos[1], self.current_player
            )
            if success:
                self.record_move(r, c, self.current_player)
                if self.board.check_win(r, c, self.current_player):
                    self.winner = self.current_player
                    self.update_game_buttons()
                    return
                if self.board.is_full():
                    self.winner = 3
                    self.update_game_buttons()
                    return
                self.current_player = 3 - self.current_player

    def save_game(self):
        if not self.move_history:
            print("棋譜為空，無法儲存")
            return
        if not os.path.exists("saves"):
            os.makedirs("saves")
        data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "mode": self.state,
            "ai_level": self.ai_level,
            "winner": self.winner,
            "moves": self.move_history,
        }
        filename = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = "_PVE" if self.state == "GAME_PVE" else "_PVP"
        filepath = os.path.join("saves", filename + suffix + ".json")
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"棋譜已儲存至: {filepath}")
        except Exception as e:
            print(f"儲存失敗: {e}")

    def start_game_pvp(self):
        self.state = "GAME_PVP"
        self.board.clear()
        self.current_player = 1
        self.winner = 0
        self.ai_level = 0
        self.move_history = []
        self.history_scroll_index = 0
        self.update_game_buttons()

    def start_game_pve(self):
        self.state = "GAME_PVE"
        self.board.clear()
        self.current_player = 1
        self.winner = 0
        self.ai.set_color(self.ai_color)
        self.move_history = []
        self.history_scroll_index = 0
        self.update_game_buttons()

    def draw(self, mouse_pos):
        if self.state == "MENU":
            self.draw_menu(mouse_pos)
        elif self.state == "MENU_DIFFICULTY":
            self.draw_difficulty(mouse_pos)
        elif self.state == "MENU_COIN_TOSS":
            self.draw_cointoss(mouse_pos)
        elif self.state == "MENU_TIMELIMIT":
            self.draw_timelimit(mouse_pos)
        elif self.state == "MENU_HISTORY":
            self.draw_history(mouse_pos)
        elif self.state in ["GAME_PVP", "GAME_PVE", "GAME_REVIEW"]:
            self.draw_game(mouse_pos)
        pygame.display.update()

    def draw_menu(self, mouse_pos):
        self.screen.fill(settings.MENU_BG_COLOR)
        title_surf = self.font_large.render("五子棋", True, settings.WHITE)
        title_rect = title_surf.get_rect(center=(settings.WIDTH // 2, 150))
        self.screen.blit(title_surf, title_rect)
        for btn in self.menu_buttons:
            btn.check_hover(mouse_pos)
            btn.draw(self.screen)

    def draw_difficulty(self, mouse_pos):
        self.screen.fill(settings.MENU_BG_COLOR)
        title_surf = self.font_large.render("請選擇電腦難度", True, settings.WHITE)
        title_rect = title_surf.get_rect(center=(settings.WIDTH // 2, 150))
        self.screen.blit(title_surf, title_rect)
        for btn in self.difficulty_buttons:
            btn.check_hover(mouse_pos)
            btn.draw(self.screen)

    def draw_timelimit(self, mouse_pos):
        self.screen.fill(settings.MENU_BG_COLOR)
        title_surf = self.font_large.render("請選擇思考時間限制", True, settings.WHITE)
        title_rect = title_surf.get_rect(center=(settings.WIDTH // 2, 100))
        self.screen.blit(title_surf, title_rect)
        for btn in self.timelimit_buttons:
            btn.check_hover(mouse_pos)
            btn.draw(self.screen)

    def draw_cointoss(self, mouse_pos):
        self.screen.fill(settings.MENU_BG_COLOR)
        msg_surf = self.font_large.render(self.toss_message, True, settings.WHITE)
        msg_rect = msg_surf.get_rect(
            center=(settings.WIDTH // 2, settings.HEIGHT // 2 - 50)
        )
        self.screen.blit(msg_surf, msg_rect)
        for btn in self.cointoss_buttons:
            btn.check_hover(mouse_pos)
            btn.draw(self.screen)

    def draw_history(self, mouse_pos):
        self.screen.fill(settings.MENU_BG_COLOR)
        title_surf = self.font_large.render(
            "選擇棋譜 (最近 6 筆)", True, settings.WHITE
        )
        title_rect = title_surf.get_rect(center=(settings.WIDTH // 2, 80))
        self.screen.blit(title_surf, title_rect)
        if not self.history_ui_items:
            msg_surf = self.font_small.render(
                "目前沒有存檔 (Saves 資料夾為空)", True, (200, 200, 200)
            )
            msg_rect = msg_surf.get_rect(
                center=(settings.WIDTH // 2, settings.HEIGHT // 2)
            )
            self.screen.blit(msg_surf, msg_rect)
        else:
            for btn_file, btn_del in self.history_ui_items:
                btn_file.check_hover(mouse_pos)
                btn_file.draw(self.screen)

                btn_del.check_hover(mouse_pos)
                btn_del.draw(self.screen)

        self.btn_history_back.check_hover(mouse_pos)
        self.btn_history_back.draw(self.screen)

    def draw_sidebar(self):
        sidebar_rect = pygame.Rect(
            settings.BOARD_PANEL_WIDTH, 0, settings.SIDEBAR_WIDTH, settings.HEIGHT
        )
        pygame.draw.rect(self.screen, settings.SIDEBAR_BG_COLOR, sidebar_rect)
        pygame.draw.line(
            self.screen,
            settings.BLACK,
            (settings.BOARD_PANEL_WIDTH, 0),
            (settings.BOARD_PANEL_WIDTH, settings.HEIGHT),
            3,
        )

        bottom_info_start_y = settings.HEIGHT - 150

        p_text = "玩家"
        ai_text = "電腦"
        if self.state == "GAME_PVE" or self.state == "GAME_REVIEW":
            if self.move_history and "電腦(黑)" in self.move_history[0]:
                black_who = ai_text
                white_who = p_text
            elif self.move_history and "玩家(黑)" in self.move_history[0]:
                black_who = p_text
                white_who = ai_text
            else:
                black_who = ai_text if self.ai_color == 1 else p_text
                white_who = ai_text if self.ai_color == 2 else p_text
        else:
            black_who = "P1"
            white_who = "P2"

        black_info = f"黑子: {black_who}"
        white_info = f"白子: {white_who}"
        surf_b = self.font_tiny.render(black_info, True, settings.BLACK)
        surf_w = self.font_tiny.render(white_info, True, settings.BLACK)

        self.screen.blit(surf_b, (settings.BOARD_PANEL_WIDTH + 20, bottom_info_start_y))
        self.screen.blit(
            surf_w, (settings.BOARD_PANEL_WIDTH + 20, bottom_info_start_y + 30)
        )

        if self.state == "GAME_PVE" or self.state == "GAME_REVIEW":
            # [修正] 對應正確的難度名稱
            level_name = {1: "初級", 2: "中級", 3: "高級", 4: "終極"}.get(self.ai_level, "")
            diff_text = f"電腦難度: {level_name}"
            surf_diff = self.font_tiny.render(diff_text, True, settings.BLACK)
            self.screen.blit(
                surf_diff, (settings.BOARD_PANEL_WIDTH + 20, bottom_info_start_y + 70)
            )

        title_surf = self.font_small.render("棋譜紀錄", True, settings.BLACK)
        self.screen.blit(title_surf, (settings.BOARD_PANEL_WIDTH + 20, 20))

        start_idx = self.history_scroll_index
        end_idx = start_idx + self.max_list_lines
        visible_history = self.move_history[start_idx:end_idx]

        list_y = 70
        for line in visible_history:
            line_surf = self.font_list.render(line, True, (30, 30, 30))
            self.screen.blit(line_surf, (settings.BOARD_PANEL_WIDTH + 20, list_y))
            list_y += self.line_height

    def draw_game(self, mouse_pos):
        self.screen.fill(settings.BG_COLOR)
        self.board.draw(self.screen)
        self.draw_sidebar()

        panel_y = settings.HEIGHT - settings.BOTTOM_PANEL_HEIGHT
        panel_rect = pygame.Rect(
            0, panel_y, settings.BOARD_PANEL_WIDTH, settings.BOTTOM_PANEL_HEIGHT
        )
        pygame.draw.rect(self.screen, (180, 160, 120), panel_rect)
        pygame.draw.line(
            self.screen,
            settings.BLACK,
            (0, panel_rect.top),
            (settings.BOARD_PANEL_WIDTH, panel_rect.top),
            3,
        )

        for btn in self.current_game_buttons:
            btn.check_hover(mouse_pos)
            btn.draw(self.screen)

        if self.state != "GAME_REVIEW" and self.winner != 0:
            text = ""
            color = (255, 0, 0)
            if self.winner == 3:
                text = "雙方平手！"
                color = (0, 0, 200)
            elif self.state == "GAME_PVP":
                text = "黑棋獲勝！" if self.winner == 1 else "白棋獲勝！"
            else:
                if self.winner == self.player_color:
                    text = "恭喜獲勝！"
                else:
                    text = "電腦獲勝！"

            overlay = pygame.Surface((600, 150))
            overlay.set_alpha(220)
            overlay.fill((200, 200, 200))
            overlay_rect = overlay.get_rect(
                center=(settings.BOARD_PANEL_WIDTH // 2, settings.HEIGHT // 2)
            )
            self.screen.blit(overlay, overlay_rect)
            win_surf = self.font_winner.render(text, True, color)
            win_rect = win_surf.get_rect(
                center=(settings.BOARD_PANEL_WIDTH // 2, settings.HEIGHT // 2)
            )
            self.screen.blit(win_surf, win_rect)

        # 繪製 AI 思考中動畫
        if self.ai_thinking:
            # 簡單的文字動畫
            text = "AI 思考中"
            
            txt_surf = self.font_large.render(text, True, (255, 50, 50))
            # 加個背景框比較清楚
            bg_rect = txt_surf.get_rect(center=(settings.BOARD_PANEL_WIDTH // 2, settings.HEIGHT // 2))
            bg_rect.inflate_ip(40, 20)
            pygame.draw.rect(self.screen, (240, 240, 240), bg_rect)
            pygame.draw.rect(self.screen, (0, 0, 0), bg_rect, 2)
            
            txt_rect = txt_surf.get_rect(center=(settings.BOARD_PANEL_WIDTH // 2, settings.HEIGHT // 2))
            self.screen.blit(txt_surf, txt_rect)


if __name__ == "__main__":
    game = GomokuGame()
    game.run()
