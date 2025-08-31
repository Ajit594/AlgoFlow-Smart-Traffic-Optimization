import pygame
from typing import Tuple

RED: Tuple[int, int, int] = (255, 0, 0)
YELLOW: Tuple[int, int, int] = (255, 255, 0)
GREEN: Tuple[int, int, int] = (0, 255, 0)
HOUSING = (50, 50, 50)

class TrafficLight:
    """
    Traffic light rendering with housing & dimmed inactive bulbs.
    States: 'red', 'yellow', 'green'.
    """

    def __init__(self, x: int, y: int, initial_state: str = 'red') -> None:
        self.x = x
        self.y = y
        self.state = initial_state
        self.colors = {'red': RED, 'yellow': YELLOW, 'green': GREEN}

    def set_state(self, state: str) -> None:
        if state not in self.colors:
            raise ValueError(f"Invalid state: {state}")
        self.state = state

    def draw(self, screen: pygame.Surface) -> None:
        # Housing
        housing_rect = pygame.Rect(self.x - 15, self.y - 25, 30, 60)
        pygame.draw.rect(screen, HOUSING, housing_rect, border_radius=5)

        # Bulbs
        radius = 8
        spacing = 20
        order = ['red', 'yellow', 'green']
        positions = [
            (self.x, self.y - spacing),
            (self.x, self.y),
            (self.x, self.y + spacing),
        ]

        for i, state in enumerate(order):
            color = self.colors[state]
            pos = positions[i]
            if self.state == state:
                pygame.draw.circle(screen, color, pos, radius)
                pygame.draw.circle(screen, (255, 255, 255), pos, radius, 2)  # highlight
            else:
                dim = tuple(c // 4 for c in color)
                pygame.draw.circle(screen, dim, pos, radius)
