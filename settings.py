# settings.py

# 視窗設定
# 原本寬度 1200，現在增加 250 給側邊欄，總寬 1450
WIDTH = 1450
HEIGHT = 1200
CAPTION = "Gomoku - Python"
FPS = 60

# 版面區塊定義
BOARD_PANEL_WIDTH = 1200 # 棋盤區域保持原本大小
SIDEBAR_WIDTH = WIDTH - BOARD_PANEL_WIDTH # 右側資訊欄寬度

# 顏色定義 (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_COLOR = (210, 180, 140)  # 棋盤木頭色
LINE_COLOR = (50, 50, 50)

# UI 顏色
BUTTON_COLOR = (230, 230, 230)
BUTTON_HOVER_COLOR = (200, 200, 200)
BUTTON_TEXT_COLOR = (0, 0, 0)
MENU_BG_COLOR = (50, 60, 70)
SIDEBAR_BG_COLOR = (240, 230, 210) # 側邊欄底色 (稍微淺一點的木頭色)

# 棋盤設定
BOARD_SIZE = 15
# 預留底部給功能按鈕的高度
BOTTOM_PANEL_HEIGHT = 150