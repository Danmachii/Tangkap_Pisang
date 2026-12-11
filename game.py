from __future__ import annotations

import json
import random

import pygame

import config
from entities import Banana, Basket, Bomb, FallingItem, GoldenBanana, Heart, Shield
from renderer import Renderer
from sound import SoundManager


class Game:
    """Core game controller managing loop, states, item spawning, and high score persistence."""

    def __init__(self) -> None:
        self.screen: pygame.Surface = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(config.WINDOW_TITLE)
        self.clock: pygame.time.Clock = pygame.time.Clock()

        self.sound: SoundManager = SoundManager()
        self.renderer: Renderer = Renderer(self.screen)
        self.basket: Basket = Basket()
        self.items: list[FallingItem] = []

        self.score: int = 0
        self.lives: int = config.INITIAL_LIVES
        self.state: str = "playing"  # playing, paused, game_over
        self.spawn_timer: int = 0
        self.is_running: bool = True

        self.high_score: int = self._load_high_score()
        self.is_new_record: bool = False
        self.speed_flash_timer: int = 0

        self.message_text: str = ""
        self.message_color: tuple[int, int, int] = config.WHITE
        self.message_timer: int = 0

    def _load_high_score(self) -> int:
        try:
            data = json.loads(config.HIGH_SCORE_FILE.read_text(encoding="utf-8"))
            value = int(data.get("high_score", 0))
            return max(0, value)
        except (OSError, ValueError, TypeError, AttributeError):
            return 0

    def _save_high_score(self, score: int) -> None:
        try:
            payload = json.dumps({"high_score": score}, indent=2)
            config.HIGH_SCORE_FILE.write_text(payload, encoding="utf-8")
        except OSError:
            pass

    def reset(self) -> None:
        self.basket.reset()
        self.items = []
        self.score = 0
        self.lives = config.INITIAL_LIVES
        self.state = "playing"
        self.spawn_timer = config.SPAWN_INTERVAL_INITIAL
        self.is_new_record = False
        self.speed_flash_timer = 0
        self.message_text = ""
        self.message_timer = 0

    def add_score(self, points: int) -> None:
        previous_score = self.score
        self.score += points

        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score(self.high_score)
            self.is_new_record = True

        # Trigger speed-up notice whenever a multiple-of-10 threshold is crossed
        if (self.score // config.SPEED_UP_MILESTONE) > (
            previous_score // config.SPEED_UP_MILESTONE
        ):
            self.speed_flash_timer = config.SPEED_FLASH_DURATION_FRAMES

    def show_message(self, text: str, color: tuple[int, int, int]) -> None:
        self.message_text = text
        self.message_color = color
        self.message_timer = config.MESSAGE_DURATION_FRAMES

    def spawn_item(self) -> FallingItem:
        x_pos = float(
            random.randint(config.SPAWN_MARGIN_X, config.SCREEN_WIDTH - config.SPAWN_MARGIN_X)
        )
        speed = min(
            random.uniform(config.SPEED_MIN, config.SPEED_BASE_MAX)
            + self.score * config.SPEED_BOOST,
            config.SPEED_MAX,
        )

        roll = random.random()
        bomb_cutoff = config.SPAWN_CHANCE_BOMB
        golden_cutoff = bomb_cutoff + config.SPAWN_CHANCE_GOLDEN_BANANA
        heart_cutoff = golden_cutoff + config.SPAWN_CHANCE_HEART
        shield_cutoff = heart_cutoff + config.SPAWN_CHANCE_SHIELD

        if roll < bomb_cutoff:
            return Bomb(x_pos, speed)
        if roll < golden_cutoff:
            return GoldenBanana(x_pos, speed)
        if roll < heart_cutoff:
            return Heart(x_pos, speed)
        if roll < shield_cutoff:
            return Shield(x_pos, speed)
        return Banana(x_pos, speed)

    def handle_input(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.is_running = False
                elif event.key == pygame.K_p:
                    if self.state == "playing":
                        self.state = "paused"
                    elif self.state == "paused":
                        self.state = "playing"
                elif event.key == pygame.K_r:
                    self.reset()
                elif event.key == pygame.K_m:
                    self.sound.toggle_mute()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.renderer.speaker_button_rect.collidepoint(event.pos):
                    self.sound.toggle_mute()

    def update(self) -> None:
        if self.state != "playing":
            return

        pressed_keys = pygame.key.get_pressed()
        self.basket.move(pressed_keys)
        self.basket.update()

        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.items.append(self.spawn_item())
            self.spawn_timer = max(
                config.SPAWN_INTERVAL_MIN,
                config.SPAWN_INTERVAL_BASE - self.score * config.SPAWN_INTERVAL_DECAY,
            )

        remaining_items: list[FallingItem] = []
        for item in self.items:
            item.update()
            if item.get_hitbox().colliderect(self.basket.rect):
                item.apply_effect(self)
            elif not item.is_off_screen():
                remaining_items.append(item)
        self.items = remaining_items

        if self.speed_flash_timer > 0:
            self.speed_flash_timer -= 1

        if self.message_timer > 0:
            self.message_timer -= 1

        if self.lives <= 0:
            self.state = "game_over"
            self.sound.play_game_over()

    def run(self) -> None:
        self.reset()
        while self.is_running:
            self.handle_input()
            self.update()
            self.renderer.render(self)
            self.clock.tick(config.FPS)
