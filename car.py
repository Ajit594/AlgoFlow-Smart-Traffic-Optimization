import pygame

class Car:
    """
    A simple representation of a car in the traffic simulation.
    """

    def __init__(self, x: int, y: int, direction: str) -> None:
        """
        Args:
            x: X position.
            y: Y position.
            direction: 'north', 'south', 'east', or 'west'.
        """
        self.x = x
        self.y = y
        self.direction = direction  # 'north', 'south', 'east', 'west'
        self.speed = 2.0
        self.width = 15
        self.height = 15
        self.color = (255, 255, 255)  # White
        self.stopped = False
        self.time_stopped = 0
        self.max_speed = 4.0
        self.acceleration = 0.2

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def move(self) -> None:
        """Updates the car's position based on its direction and current speed."""
        if not self.stopped:
            if self.direction == 'north':
                self.y -= self.speed
            elif self.direction == 'south':
                self.y += self.speed
            elif self.direction == 'east':
                self.x += self.speed
            elif self.direction == 'west':
                self.x -= self.speed

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.color, self.rect)

    def reset(self, new_x: int, new_y: int, new_direction: str) -> None:
        """Resets to a new starting position and direction; also resets motion stats."""
        self.x = new_x
        self.y = new_y
        self.direction = new_direction
        self.stopped = False
        self.speed = 2.0
        self.time_stopped = 0
