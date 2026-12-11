from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

import config

if TYPE_CHECKING:
    from game import Game


class FallingItem:
    """Base class for falling objects with position, hitbox, and catch effects."""

    def __init__(self, x: float, speed: float, item_type: str, radius: int = 14) -> None:
        self.x: float = x
        self.y: float = -20.0
        self.speed: float = speed
        self.item_type: str = item_type
        self.radius: int = radius

    def update(self) -> None:
        self.y += self.speed

    def get_hitbox(self) -> pygame.Rect:
        radius = self.radius
        return pygame.Rect(int(self.x - radius), int(self.y - radius), radius * 2, radius * 2)

    def is_off_screen(self) -> bool:
        return self.y > config.SCREEN_HEIGHT + 20

    def apply_effect(self, game: Game) -> None:
        raise NotImplementedError


class Banana(FallingItem):
    def __init__(self, x: float, speed: float) -> None:
        super().__init__(x, speed, "banana")

    def apply_effect(self, game: Game) -> None:
        game.add_score(1)
        game.sound.play_banana()


class GoldenBanana(FallingItem):
    def __init__(self, x: float, speed: float) -> None:
        super().__init__(x, speed, "golden_banana")
        self.shimmer_tick: int = 0

    def update(self) -> None:
        super().update()
        self.shimmer_tick += 1

    def apply_effect(self, game: Game) -> None:
        game.add_score(2)
        game.show_message("+2 PISANG EMAS!", config.GOLD)
        game.sound.play_golden_banana()


class Heart(FallingItem):
    def __init__(self, x: float, speed: float) -> None:
        super().__init__(x, speed, "heart")

    def apply_effect(self, game: Game) -> None:
        if game.lives < config.MAX_LIVES:
            game.lives += 1
            game.show_message("+1 NYAWA!", config.HEART_RED)
        else:
            game.add_score(1)
            game.show_message("NYAWA FULL! (+1 Skor)", config.YELLOW)
        game.sound.play_heart()


class Shield(FallingItem):
    def __init__(self, x: float, speed: float) -> None:
        super().__init__(x, speed, "shield")

    def apply_effect(self, game: Game) -> None:
        game.basket.activate_shield()
        game.show_message("SHIELD AKTIF!", config.CYAN)
        game.sound.play_shield()


class Bomb(FallingItem):
    def __init__(self, x: float, speed: float) -> None:
        super().__init__(x, speed, "bomb")

    def apply_effect(self, game: Game) -> None:
        if game.basket.is_shield_active():
            game.show_message("BOM DITAHAN SHIELD!", config.CYAN)
            game.sound.play_shield_block()
        else:
            game.lives -= 1
            game.sound.play_bomb()
