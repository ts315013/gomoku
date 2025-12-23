import pygame
import settings

class Button:
    def __init__(self, x, y, width, height, text, font, action_code=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.action_code = action_code # 用來識別這個按鈕的功能 (例如 'PVP', 'QUIT')
        self.is_hovered = False

    def draw(self, screen):
        # 根據滑鼠是否懸停改變顏色
        color = settings.BUTTON_HOVER_COLOR if self.is_hovered else settings.BUTTON_COLOR
        
        # 畫按鈕底圖
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, settings.BLACK, self.rect, 2) # 畫黑框

        # 畫文字 (置中)
        text_surf = self.font.render(self.text, True, settings.BUTTON_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        """檢查滑鼠是否在按鈕上"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos):
        """檢查是否被點擊"""
        return self.rect.collidepoint(mouse_pos)