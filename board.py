import pygame
import settings

class Board:
    def __init__(self, width, height):
        self.grid_count = settings.BOARD_SIZE
        # 0: 空, 1: 黑棋, 2: 白棋
        self.grid = [[0 for _ in range(self.grid_count)] for _ in range(self.grid_count)]
        self.update_layout(width, height)

    def update_layout(self, screen_width, screen_height):
        """根據視窗大小重算版面配置"""
        available_height = screen_height - settings.BOTTOM_PANEL_HEIGHT
        usable_dim = min(screen_width, available_height) * 0.9
        
        self.cell_size = int(usable_dim / (self.grid_count - 1))
        self.pixel_size = (self.grid_count - 1) * self.cell_size
        
        self.start_x = (screen_width - self.pixel_size) // 2
        self.start_y = (available_height - self.pixel_size) // 2
        
        self.piece_radius = int(self.cell_size * 0.4)

    def handle_click(self, x, y, player):
        relative_x = x - self.start_x
        relative_y = y - self.start_y
        
        col = round(relative_x / self.cell_size)
        row = round(relative_y / self.cell_size)

        if not (0 <= col < self.grid_count and 0 <= row < self.grid_count):
            return False, None, None

        if self.grid[row][col] != 0:
            return False, None, None

        self.grid[row][col] = player
        print(f"玩家 {player} 下在 ({row}, {col})")
        return True, row, col

    def check_win(self, row, col, player):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            r, c = row + dr, col + dc
            while 0 <= r < self.grid_count and 0 <= c < self.grid_count and self.grid[r][c] == player:
                count += 1
                r += dr
                c += dc
            r, c = row - dr, col - dc
            while 0 <= r < self.grid_count and 0 <= c < self.grid_count and self.grid[r][c] == player:
                count += 1
                r -= dr
                c -= dc
            if count >= 5:
                return True
        return False

    def is_full(self):
        """檢查棋盤是否已滿 (平手判斷用)"""
        for r in range(self.grid_count):
            for c in range(self.grid_count):
                if self.grid[r][c] == 0:
                    return False # 只要還有空格就不是滿的
        return True

    def draw(self, screen):
        for i in range(self.grid_count):
            line_x = self.start_x + i * self.cell_size
            pygame.draw.line(screen, settings.LINE_COLOR, 
                             (line_x, self.start_y), 
                             (line_x, self.start_y + self.pixel_size), 2)

            line_y = self.start_y + i * self.cell_size
            pygame.draw.line(screen, settings.LINE_COLOR, 
                             (self.start_x, line_y), 
                             (self.start_x + self.pixel_size, line_y), 2)
            
            # 繪製座標數字 (使用簡單字型)
            font = pygame.font.SysFont("arial", 12)
            # 上方 X 軸座標
            text = font.render(str(i), True, settings.BLACK)
            text_rect = text.get_rect(center=(line_x, self.start_y - 15))
            screen.blit(text, text_rect)
            
            # 左側 Y 軸座標
            text = font.render(str(i), True, settings.BLACK)
            text_rect = text.get_rect(center=(self.start_x - 15, line_y))
            screen.blit(text, text_rect)
        
        center = self.grid_count // 2
        stars = [(3, 3), (3, 11), (11, 3), (11, 11), (center, center)]
        for r, c in stars:
            sx = self.start_x + c * self.cell_size
            sy = self.start_y + r * self.cell_size
            pygame.draw.circle(screen, settings.LINE_COLOR, (sx, sy), 5)

        for r in range(self.grid_count):
            for c in range(self.grid_count):
                piece = self.grid[r][c]
                if piece != 0:
                    cx = self.start_x + c * self.cell_size
                    cy = self.start_y + r * self.cell_size
                    color = settings.BLACK if piece == 1 else settings.WHITE
                    pygame.draw.circle(screen, color, (cx, cy), self.piece_radius)
                    if piece == 1: 
                        pygame.draw.circle(screen, (100,100,100), (cx, cy), self.piece_radius, 1)
                    else:
                        pygame.draw.circle(screen, settings.BLACK, (cx, cy), self.piece_radius, 1)

    def clear(self):
        self.grid = [[0 for _ in range(self.grid_count)] for _ in range(self.grid_count)]