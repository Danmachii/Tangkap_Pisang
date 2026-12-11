from __future__ import annotations

import pygame

import config


class Basket:
    """Player-controlled wooden basket and shield timer state."""

    def __init__(self) -> None:
        self.rect = pygame.Rect(
            config.SCREEN_WIDTH // 2 - config.BASKET_WIDTH // 2,
            config.BASKET_Y,
            config.BASKET_WIDTH,
            config.BASKET_HEIGHT,
        )
        self.speed: int = config.BASKET_SPEED
        self.shield_timer: int = 0
        self.shield_tick: int = 0

    def reset(self) -> None:
        self.rect.centerx = config.SCREEN_WIDTH // 2
        self.shield_timer = 0
        self.shield_tick = 0

    def is_shield_active(self) -> bool:
        return self.shield_timer > 0

    def activate_shield(self, duration_frames: int = config.SHIELD_DURATION_FRAMES) -> None:
        self.shield_timer = duration_frames

    def get_shield_remaining_seconds(self) -> int:
        if self.shield_timer <= 0:
            return 0
        return (self.shield_timer // config.FPS) + 1

    def move(self, pressed_keys: pygame.key.ScancodeWrapper) -> None:
        if pressed_keys[pygame.K_LEFT] or pressed_keys[pygame.K_a]:
            self.rect.x -= self.speed
        if pressed_keys[pygame.K_RIGHT] or pressed_keys[pygame.K_d]:
            self.rect.x += self.speed

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > config.SCREEN_WIDTH:
            self.rect.right = config.SCREEN_WIDTH

    def update(self) -> None:
        if self.shield_timer > 0:
            self.shield_timer -= 1
            self.shield_tick += 1
