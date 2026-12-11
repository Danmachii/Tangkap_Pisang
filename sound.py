from __future__ import annotations

import array
import math
import random

import pygame


class SoundManager:
    """Procedural sound effect generator using pygame.mixer without external audio files."""

    SAMPLE_RATE = 22050
    MAX_AMPLITUDE = 32767

    def __init__(self) -> None:
        self.is_muted: bool = False
        self._is_ready: bool = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._initialize_mixer()

    def _initialize_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=self.SAMPLE_RATE,
                    size=-16,
                    channels=1,
                    buffer=512,
                )
            self._is_ready = True
            self._build_sounds()
        except pygame.error:
            self._is_ready = False

    def _build_sounds(self) -> None:
        self._sounds = {
            "banana": self._create_tone_sequence([(520.0, 0.045, 0.28), (780.0, 0.055, 0.26)]),
            "golden_banana": self._create_tone_sequence(
                [(660.0, 0.055, 0.25), (880.0, 0.06, 0.27), (1320.0, 0.11, 0.28)]
            ),
            "heart": self._create_tone_sequence(
                [(523.25, 0.06, 0.25), (659.25, 0.065, 0.26), (783.99, 0.095, 0.27)]
            ),
            "shield": self._create_sweep(360.0, 960.0, 0.22, volume=0.26, add_harmonic=True),
            "shield_block": self._create_sweep(760.0, 420.0, 0.16, volume=0.3, add_harmonic=True),
            "bomb": self._create_explosion(0.28, volume=0.38),
            "game_over": self._create_tone_sequence(
                [(392.0, 0.13, 0.28), (329.63, 0.14, 0.26), (220.0, 0.24, 0.3)]
            ),
        }

    def _create_tone_sequence(
        self, notes: list[tuple[float, float, float]]
    ) -> pygame.mixer.Sound:
        samples = array.array("h")
        for freq, duration, volume in notes:
            count = int(self.SAMPLE_RATE * duration)
            for i in range(count):
                t = i / self.SAMPLE_RATE
                envelope = self._envelope(i, count)
                wave = math.sin(2.0 * math.pi * freq * t)
                sample = int(wave * envelope * volume * self.MAX_AMPLITUDE)
                samples.append(max(-self.MAX_AMPLITUDE, min(self.MAX_AMPLITUDE, sample)))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _create_sweep(
        self,
        start_freq: float,
        end_freq: float,
        duration: float,
        volume: float,
        add_harmonic: bool = False,
    ) -> pygame.mixer.Sound:
        samples = array.array("h")
        count = int(self.SAMPLE_RATE * duration)
        phase = 0.0
        for i in range(count):
            progress = i / max(1, count - 1)
            freq = start_freq + (end_freq - start_freq) * progress
            phase += 2.0 * math.pi * freq / self.SAMPLE_RATE
            wave = math.sin(phase)
            if add_harmonic:
                wave = 0.72 * wave + 0.28 * math.sin(phase * 2.0)
            envelope = self._envelope(i, count)
            sample = int(wave * envelope * volume * self.MAX_AMPLITUDE)
            samples.append(max(-self.MAX_AMPLITUDE, min(self.MAX_AMPLITUDE, sample)))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _create_explosion(self, duration: float, volume: float) -> pygame.mixer.Sound:
        samples = array.array("h")
        count = int(self.SAMPLE_RATE * duration)
        rng = random.Random(42)
        phase = 0.0
        low_pass = 0.0
        for i in range(count):
            progress = i / max(1, count - 1)
            decay = (1.0 - progress) ** 1.8
            bass_freq = 140.0 * (1.0 - 0.72 * progress)
            phase += 2.0 * math.pi * bass_freq / self.SAMPLE_RATE
            noise = rng.uniform(-1.0, 1.0)
            low_pass = 0.78 * low_pass + 0.22 * noise
            wave = 0.55 * math.sin(phase) + 0.45 * low_pass
            sample = int(wave * decay * volume * self.MAX_AMPLITUDE)
            samples.append(max(-self.MAX_AMPLITUDE, min(self.MAX_AMPLITUDE, sample)))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    @staticmethod
    def _envelope(index: int, total: int) -> float:
        attack = max(1, int(total * 0.08))
        release = max(1, int(total * 0.25))
        if index < attack:
            return index / attack
        if index > total - release:
            return max(0.0, (total - index) / release)
        return 1.0

    def toggle_mute(self) -> bool:
        self.is_muted = not self.is_muted
        return self.is_muted

    def _play(self, name: str) -> None:
        if self.is_muted or not self._is_ready:
            return
        sound = self._sounds.get(name)
        if sound is not None:
            sound.play()

    def play_banana(self) -> None:
        self._play("banana")

    def play_golden_banana(self) -> None:
        self._play("golden_banana")

    def play_heart(self) -> None:
        self._play("heart")

    def play_shield(self) -> None:
        self._play("shield")

    def play_shield_block(self) -> None:
        self._play("shield_block")

    def play_bomb(self) -> None:
        self._play("bomb")

    def play_game_over(self) -> None:
        self._play("game_over")
