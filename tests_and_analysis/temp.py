import pygame
import sys
import settings
from board import Board

class GomokuGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(settings.CAPTION)
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.board = Board(settings.WIDTH, settings.HEIGHT)

    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(settings.FPS)
        
        pygame.quit()
        sys.exit()

    def handle_events(self):
        # 用來記錄是否有視窗大小改變的變數
        new_size = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.VIDEORESIZE:
                # 這裡不要立刻 set_mode，而是先記錄下最新的寬高
                new_size = (event.w, event.h)
            
            # 這裡之後會加入滑鼠點擊偵測 (MOUSEBUTTONDOWN)

# ... (上面程式碼不變)

        # 事件迴圈結束後，檢查是否有新的尺寸需要更新
        if new_size:
            width, height = new_size
            # 加入一個最小保護
            if width < 400: width = 400
            if height < 400: height = 400

            print(f"【視窗改變】寬: {width}, 高: {height}, 基準邊長(取小): {min(width, height)}") ### 新增這行

            # 1. 更新螢幕畫布大小
            self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
            # 2. 通知棋盤重新計算大小與位置
            self.board.update_layout(width, height)
            
            print(f"【棋盤更新】單格大小: {self.board.cell_size}, 棋盤總寬: {self.board.pixel_size}") ### 新增這行

    def draw(self):
        self.screen.fill(settings.BG_COLOR)
        self.board.draw(self.screen)
        pygame.display.update()

if __name__ == "__main__":
    game = GomokuGame()
    game.run()