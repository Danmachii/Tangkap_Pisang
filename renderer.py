from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

import config
from entities.basket import Basket
from entities.items import Banana, Bomb, FallingItem, GoldenBanana, Heart, Shield

if TYPE_CHECKING:
    from game import Game


def lerp_color(
    start_color: tuple[int, int, int],
    end_color: tuple[int, int, int],
    ratio: float,
) -> tuple[int, int, int]:
    return tuple(int(a + (b - a) * ratio) for a, b in zip(start_color, end_color))


class Renderer:
    """Handles all drawing: pre-rendered forest background, entities, HUD, and overlays."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen: pygame.Surface = screen
        self.font_large: pygame.font.Font = pygame.font.SysFont("arial", 54, bold=True)
        self.font_medium: pygame.font.Font = pygame.font.SysFont("arial", 24, bold=True)
        self.font_small: pygame.font.Font = pygame.font.SysFont("arial", 18)

        self.speaker_button_rect: pygame.Rect = pygame.Rect(*config.SPEAKER_BUTTON_RECT)
        self._background: pygame.Surface = self._build_background()
        self._item_shadow_surface: pygame.Surface = self._build_ellipse_shadow(
            22, 8, config.SHADOW_ITEM
        )
        self._basket_shadow_surface: pygame.Surface = self._build_ellipse_shadow(
            config.BASKET_WIDTH - 6, 12, config.SHADOW_SOFT
        )
        self._pause_overlay: pygame.Surface = self._build_overlay(config.PAUSE_OVERLAY)
        self._game_over_overlay: pygame.Surface = self._build_overlay(config.GAME_OVER_OVERLAY)

    @staticmethod
    def _build_ellipse_shadow(
        width: int, height: int, color: tuple[int, int, int, int]
    ) -> pygame.Surface:
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(surface, color, (0, 0, width, height))
        return surface

    @staticmethod
    def _build_overlay(color: tuple[int, int, int, int]) -> pygame.Surface:
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(color)
        return overlay

    @staticmethod
    def _draw_tree(
        surface: pygame.Surface,
        x: int,
        base_y: int,
        size: int,
        trunk_color: tuple[int, int, int],
        leaf_color: tuple[int, int, int],
    ) -> None:
        trunk_width = max(4, int(size * 0.16))
        trunk_height = int(size * 0.9)
        pygame.draw.rect(
            surface,
            trunk_color,
            (x - trunk_width // 2, base_y - trunk_height, trunk_width, trunk_height),
        )

        crown_y = base_y - trunk_height
        pygame.draw.circle(surface, leaf_color, (x, crown_y - int(size * 0.18)), int(size * 0.46))
        pygame.draw.circle(
            surface,
            leaf_color,
            (x - int(size * 0.26), crown_y + int(size * 0.04)),
            int(size * 0.34),
        )
        pygame.draw.circle(
            surface,
            leaf_color,
            (x + int(size * 0.26), crown_y + int(size * 0.04)),
            int(size * 0.34),
        )
        highlight = lerp_color(leaf_color, config.WHITE, 0.14)
        pygame.draw.circle(
            surface,
            highlight,
            (x - int(size * 0.12), crown_y - int(size * 0.24)),
            int(size * 0.22),
        )

    def _build_background(self) -> pygame.Surface:
        surface = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))

        for y in range(config.SCREEN_HEIGHT):
            ratio = y / (config.SCREEN_HEIGHT - 1)
            color = lerp_color(config.SKY_TOP, config.SKY_HORIZON, ratio)
            pygame.draw.line(surface, color, (0, y), (config.SCREEN_WIDTH, y))

        pygame.draw.ellipse(surface, config.HILL_FAR, (-180, 245, 560, 300))
        pygame.draw.ellipse(surface, config.HILL_MID, (230, 270, 560, 280))
        pygame.draw.ellipse(surface, config.HILL_NEAR, (-60, 305, 520, 250))

        ground_y = config.SCREEN_HEIGHT - 80
        pygame.draw.rect(surface, config.GROUND_BASE, (0, ground_y, config.SCREEN_WIDTH, 80))
        pygame.draw.rect(surface, config.GROUND_EDGE, (0, ground_y, config.SCREEN_WIDTH, 10))

        for x, base_y, size in [(70, 372, 62), (300, 344, 46), (540, 374, 66)]:
            self._draw_tree(
                surface, x, base_y, size, config.TREE_TRUNK_BACK, config.TREE_LEAVES_BACK
            )

        # Keep foreground trees at the edges so the central playfield stays clear
        for x, base_y, size in [(30, 420, 112), (95, 418, 86), (505, 418, 90), (572, 420, 120)]:
            self._draw_tree(
                surface, x, base_y, size, config.TREE_TRUNK_FRONT, config.TREE_LEAVES_FRONT
            )

        for x in (170, 240, 360, 430):
            pygame.draw.circle(surface, config.BUSH_DARK, (x, config.SCREEN_HEIGHT - 78), 14)
            pygame.draw.circle(surface, config.BUSH_LIGHT, (x + 12, config.SCREEN_HEIGHT - 74), 10)

        return surface

    def render(self, game: Game) -> None:
        self.screen.blit(self._background, (0, 0))

        for item in game.items:
            self._draw_item(item)

        self._draw_basket(game.basket)
        self._draw_hud(game)

        if game.state == "paused":
            self._draw_pause_screen()
        elif game.state == "game_over":
            self._draw_game_over_screen(game)

        pygame.display.flip()

    def _draw_item(self, item: FallingItem) -> None:
        cx, cy = int(item.x), int(item.y)
        self.screen.blit(self._item_shadow_surface, (cx - 11, cy + 12))

        if isinstance(item, GoldenBanana):
            self._draw_golden_banana(cx, cy, item.shimmer_tick)
        elif isinstance(item, Banana):
            self._draw_banana(cx, cy)
        elif isinstance(item, Heart):
            self._draw_heart_item(cx, cy)
        elif isinstance(item, Shield):
            self._draw_shield_item(cx, cy)
        elif isinstance(item, Bomb):
            self._draw_bomb(cx, cy)

    @staticmethod
    def _build_banana_polygon(
        cx: int, cy: int, base_thickness: float, peak_thickness: float
    ) -> tuple[list[tuple[float, float]], tuple[float, float]]:
        # Combine inner and outer arcs to produce tapered banana tips
        arc_cy = cy - 16
        outer_arc: list[tuple[float, float]] = []
        inner_arc: list[tuple[float, float]] = []
        for i in range(13):
            t = i / 12
            rad = math.radians(25 + t * 130)
            thickness = base_thickness + peak_thickness * math.sin(math.pi * t)
            px = cx + math.cos(rad) * 18
            py = arc_cy + math.sin(rad) * 18
            outer_arc.append((px + math.cos(rad) * thickness, py + math.sin(rad) * thickness))
            inner_arc.append((px - math.cos(rad) * thickness, py - math.sin(rad) * thickness))
        return outer_arc + inner_arc[::-1], outer_arc[-1]

    def _draw_banana(self, cx: int, cy: int) -> None:
        polygon, stem_tip = self._build_banana_polygon(cx, cy, 1.0, 6.0)
        pygame.draw.polygon(self.screen, config.YELLOW, polygon)
        pygame.draw.polygon(self.screen, config.BANANA_OUTLINE, polygon, 2)
        pygame.draw.circle(
            self.screen, config.MONKEY_FUR, (int(stem_tip[0]), int(stem_tip[1])), 3
        )

    def _draw_golden_banana(self, cx: int, cy: int, shimmer_tick: int) -> None:
        polygon, stem_tip = self._build_banana_polygon(cx, cy, 1.2, 6.5)
        pygame.draw.polygon(self.screen, config.GOLD, polygon)
        pygame.draw.polygon(self.screen, config.GOLD_OUTLINE, polygon, 2)
        pygame.draw.circle(
            self.screen, config.BASKET_DARK_BROWN, (int(stem_tip[0]), int(stem_tip[1])), 3
        )

        phase = (shimmer_tick % 30) / 30.0
        shimmer_radius = max(1, int(2 + 2 * math.sin(phase * math.pi * 2)))
        pygame.draw.circle(self.screen, config.GOLD_BRIGHT, (cx - 4, cy - 8), shimmer_radius)
        pygame.draw.circle(self.screen, config.WHITE, (cx + 6, cy + 4), 2)

    def _draw_heart_item(self, cx: int, cy: int) -> None:
        pygame.draw.circle(self.screen, config.HEART_RED, (cx - 5, cy - 3), 6)
        pygame.draw.circle(self.screen, config.HEART_RED, (cx + 5, cy - 3), 6)
        pygame.draw.polygon(
            self.screen, config.HEART_RED, [(cx - 10, cy - 1), (cx + 10, cy - 1), (cx, cy + 10)]
        )
        pygame.draw.circle(self.screen, config.WHITE, (cx - 6, cy - 5), 2)

    def _draw_shield_item(self, cx: int, cy: int) -> None:
        pygame.draw.circle(self.screen, config.CYAN, (cx, cy), 13)
        pygame.draw.circle(self.screen, config.CYAN_LIGHT, (cx, cy), 10)
        emblem = [
            (cx - 5, cy - 6),
            (cx + 5, cy - 6),
            (cx + 5, cy),
            (cx, cy + 6),
            (cx - 5, cy),
        ]
        pygame.draw.polygon(self.screen, config.SHIELD_EMBLEM_BLUE, emblem)

    def _draw_bomb(self, cx: int, cy: int) -> None:
        pygame.draw.circle(self.screen, config.DARK_GRAY, (cx, cy), 14)
        pygame.draw.circle(self.screen, config.WHITE, (cx - 5, cy - 5), 3)
        pygame.draw.line(self.screen, config.WHITE, (cx + 6, cy - 11), (cx + 12, cy - 18), 2)
        pygame.draw.circle(self.screen, config.ORANGE, (cx + 12, cy - 18), 3)

    def _draw_monkey(self, center_x: int, top_y: int) -> None:
        # top_y aligns with the top rim of the basket
        pygame.draw.line(
            self.screen, config.MONKEY_FUR, (center_x - 16, top_y - 30), (center_x - 40, top_y - 3), 7
        )
        pygame.draw.line(
            self.screen, config.MONKEY_FUR, (center_x + 16, top_y - 30), (center_x + 40, top_y - 3), 7
        )

        pygame.draw.ellipse(
            self.screen, config.MONKEY_FUR, (center_x - 21, top_y - 42, 42, 38)
        )
        pygame.draw.ellipse(
            self.screen, config.MONKEY_SKIN, (center_x - 13, top_y - 36, 26, 26)
        )
        pygame.draw.ellipse(
            self.screen, config.MONKEY_DETAIL, (center_x - 14, top_y - 8, 13, 7)
        )
        pygame.draw.ellipse(
            self.screen, config.MONKEY_DETAIL, (center_x + 1, top_y - 8, 13, 7)
        )

        pygame.draw.circle(self.screen, config.MONKEY_FUR, (center_x - 19, top_y - 55), 9)
        pygame.draw.circle(self.screen, config.MONKEY_FUR, (center_x + 19, top_y - 55), 9)
        pygame.draw.circle(self.screen, config.MONKEY_SKIN, (center_x - 19, top_y - 55), 4)
        pygame.draw.circle(self.screen, config.MONKEY_SKIN, (center_x + 19, top_y - 55), 4)

        pygame.draw.circle(self.screen, config.MONKEY_FUR, (center_x, top_y - 54), 20)
        pygame.draw.ellipse(
            self.screen, config.MONKEY_SKIN, (center_x - 14, top_y - 60, 28, 26)
        )
        pygame.draw.circle(self.screen, config.DARK_GRAY, (center_x - 6, top_y - 53), 2)
        pygame.draw.circle(self.screen, config.DARK_GRAY, (center_x + 6, top_y - 53), 2)
        pygame.draw.circle(self.screen, config.MONKEY_DETAIL, (center_x, top_y - 47), 2)
        pygame.draw.arc(
            self.screen,
            config.MONKEY_DETAIL,
            (center_x - 8, top_y - 48, 16, 12),
            math.pi,
            2 * math.pi,
            2,
        )

    def _draw_basket(self, basket: Basket) -> None:
        rect = basket.rect

        # Subtle ground shadow directly beneath the basket
        self.screen.blit(self._basket_shadow_surface, (rect.left + 3, rect.bottom - 3))

        self._draw_monkey(rect.centerx, rect.top)

        pygame.draw.rect(self.screen, config.BASKET_BROWN, rect, border_radius=8)
        pygame.draw.rect(self.screen, config.BASKET_DARK_BROWN, rect, 2, border_radius=8)
        pygame.draw.line(
            self.screen,
            config.BASKET_LIGHT_BROWN,
            (rect.left + 4, rect.top + 3),
            (rect.right - 4, rect.top + 3),
            2,
        )

        for weave_x in range(rect.left + 12, rect.right - 6, 14):
            pygame.draw.line(
                self.screen,
                config.BASKET_DARK_BROWN,
                (weave_x, rect.top + 5),
                (weave_x, rect.bottom - 4),
                1,
            )
        pygame.draw.line(
            self.screen,
            config.BASKET_DARK_BROWN,
            (rect.left + 4, rect.centery + 2),
            (rect.right - 4, rect.centery + 2),
            1,
        )

        if basket.is_shield_active():
            pulse = math.sin(basket.shield_tick * 0.15) * 3
            radius = int(58 + pulse)
            bubble_size = radius * 2 + 10
            bubble_surface = pygame.Surface((bubble_size, bubble_size), pygame.SRCALPHA)
            center = (radius + 5, radius + 5)
            pygame.draw.circle(bubble_surface, config.SHIELD_BUBBLE_FILL, center, radius)
            pygame.draw.circle(bubble_surface, config.SHIELD_BUBBLE_EDGE, center, radius, 3)
            self.screen.blit(
                bubble_surface,
                (rect.centerx - radius - 5, rect.centery - 24 - radius - 5),
            )

    def _draw_speaker_button(self, is_muted: bool) -> None:
        btn = self.speaker_button_rect
        badge = pygame.Surface((btn.width, btn.height), pygame.SRCALPHA)
        bg_color = config.SPEAKER_BG_MUTED if is_muted else config.SPEAKER_BG_ACTIVE
        pygame.draw.rect(badge, bg_color, (0, 0, btn.width, btn.height), border_radius=6)
        self.screen.blit(badge, btn.topleft)

        icon_color = config.RED if is_muted else config.WHITE
        ox, oy = btn.left + 6, btn.centery

        # Speaker body and cone
        pygame.draw.rect(self.screen, icon_color, (ox, oy - 3, 4, 6))
        pygame.draw.polygon(
            self.screen,
            icon_color,
            [(ox + 4, oy - 3), (ox + 9, oy - 7), (ox + 9, oy + 7), (ox + 4, oy + 3)],
        )

        if is_muted:
            pygame.draw.line(self.screen, config.RED, (ox + 12, oy - 4), (ox + 18, oy + 4), 2)
            pygame.draw.line(self.screen, config.RED, (ox + 18, oy - 4), (ox + 12, oy + 4), 2)
        else:
            pygame.draw.arc(
                self.screen,
                config.WHITE,
                (ox + 9, oy - 5, 6, 10),
                -math.pi / 3,
                math.pi / 3,
                2,
            )
            pygame.draw.arc(
                self.screen,
                config.WHITE,
                (ox + 11, oy - 8, 9, 16),
                -math.pi / 3,
                math.pi / 3,
                2,
            )

    def _draw_hud(self, game: Game) -> None:
        score_text = self.font_medium.render(f"Pisang: {game.score}", True, config.WHITE)
        self.screen.blit(score_text, (15, 12))

        for i in range(game.lives):
            cx = 25 + i * 26
            cy = 54
            pygame.draw.circle(self.screen, config.HEART_RED, (cx - 4, cy - 2), 6)
            pygame.draw.circle(self.screen, config.HEART_RED, (cx + 4, cy - 2), 6)
            pygame.draw.polygon(
                self.screen, config.HEART_RED, [(cx - 9, cy), (cx + 9, cy), (cx, cy + 9)]
            )

        self._draw_speaker_button(game.sound.is_muted)

        high_score_text = self.font_medium.render(
            f"Tertinggi: {game.high_score}", True, config.YELLOW
        )
        high_score_x = self.speaker_button_rect.left - 10 - high_score_text.get_width()
        self.screen.blit(high_score_text, (high_score_x, 12))

        if game.basket.is_shield_active():
            remaining = game.basket.get_shield_remaining_seconds()
            shield_text = self.font_medium.render(f"SHIELD: {remaining}s", True, config.CYAN)
            self.screen.blit(
                shield_text, (config.SCREEN_WIDTH - 15 - shield_text.get_width(), 44)
            )

        if game.message_timer > 0 and game.message_text:
            popup_text = self.font_medium.render(game.message_text, True, game.message_color)
            self.screen.blit(
                popup_text, (config.SCREEN_WIDTH // 2 - popup_text.get_width() // 2, 54)
            )

        if game.speed_flash_timer > 0:
            speed_text = self.font_small.render("Makin cepat!", True, config.ORANGE)
            speed_text.set_alpha(min(255, game.speed_flash_timer * 6))
            self.screen.blit(
                speed_text, (config.SCREEN_WIDTH // 2 - speed_text.get_width() // 2, 88)
            )

        controls_text = self.font_small.render(
            "Panah / A-D: gerak | P: jeda | R: ulang | M: suara | ESC: keluar",
            True,
            config.HUD_HINT_COLOR,
        )
        self.screen.blit(
            controls_text,
            (config.SCREEN_WIDTH // 2 - controls_text.get_width() // 2, config.SCREEN_HEIGHT - 22),
        )

    def _draw_pause_screen(self) -> None:
        self.screen.blit(self._pause_overlay, (0, 0))

        title = self.font_large.render("PAUSED", True, config.YELLOW)
        subtitle = self.font_medium.render("Tekan [P] untuk lanjut main", True, config.WHITE)
        self.screen.blit(
            title, (config.SCREEN_WIDTH // 2 - title.get_width() // 2, config.SCREEN_HEIGHT // 2 - 50)
        )
        self.screen.blit(
            subtitle,
            (config.SCREEN_WIDTH // 2 - subtitle.get_width() // 2, config.SCREEN_HEIGHT // 2 + 20),
        )

    def _draw_game_over_screen(self, game: Game) -> None:
        self.screen.blit(self._game_over_overlay, (0, 0))

        title = self.font_large.render("GAME OVER", True, config.RED)
        score_text = self.font_medium.render(f"Pisang: {game.score}", True, config.WHITE)
        high_score_text = self.font_medium.render(
            f"Tertinggi: {game.high_score}", True, config.YELLOW
        )
        hint_text = self.font_medium.render(
            "Tekan R untuk main lagi, ESC untuk keluar", True, config.WHITE
        )

        center_x = config.SCREEN_WIDTH // 2
        center_y = config.SCREEN_HEIGHT // 2

        self.screen.blit(title, (center_x - title.get_width() // 2, center_y - 110))
        self.screen.blit(score_text, (center_x - score_text.get_width() // 2, center_y - 35))
        self.screen.blit(
            high_score_text, (center_x - high_score_text.get_width() // 2, center_y - 2)
        )

        if game.is_new_record:
            record_text = self.font_medium.render("REKOR BARU!", True, config.ORANGE)
            self.screen.blit(record_text, (center_x - record_text.get_width() // 2, center_y + 32))

        self.screen.blit(hint_text, (center_x - hint_text.get_width() // 2, center_y + 85))
