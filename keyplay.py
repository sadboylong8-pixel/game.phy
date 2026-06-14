import pygame


class InputControls:
    """Base/input abstraction for control mappings."""


class Controls(InputControls):
    LEFT = pygame.K_LEFT
    RIGHT = pygame.K_RIGHT
    UP = pygame.K_UP
    DOWN = pygame.K_DOWN
    SHOOT = pygame.K_SPACE
    PAUSE = pygame.K_ESCAPE


def describe_controls():
    return [
        "Move with arrow keys.",
        "Press SPACE to shoot.",
        "Press ESC to pause or return to the menu.",
    ]
