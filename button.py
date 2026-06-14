import pygame


class UIElement:
    """Base class for simple UI elements that have a rect and basic colors."""

    def __init__(self, x, y, width, height, bg=(30, 120, 220), fg=(255, 255, 255), hover=(80, 180, 255)):
        self.rect = pygame.Rect(x, y, width, height)
        self.bg = bg
        self.fg = fg
        self.hover = hover

    def is_hovered(self, pos):
        return self.rect.collidepoint(pos)


class Button(UIElement):
    def __init__(self, x, y, width, height, text, font, bg=(30, 120, 220), fg=(255, 255, 255), hover=(80, 180, 255)):
        super().__init__(x, y, width, height, bg=bg, fg=fg, hover=hover)
        self.text = text
        self.font = font

    def draw(self, surface):
        color = self.hover if self.is_hovered(pygame.mouse.get_pos()) else self.bg
        shadow_rect = self.rect.move(0, 5)
        pygame.draw.rect(surface, (5, 10, 30), shadow_rect, border_radius=8)
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (230, 245, 255), self.rect, 2, border_radius=8)
        text_surface = self.font.render(self.text, True, self.fg)
        surface.blit(
            text_surface,
            (
                self.rect.centerx - text_surface.get_width() / 2,
                self.rect.centery - text_surface.get_height() / 2,
            ),
        )

