import math
import os
from array import array

import pygame


class AudioManager:
    """Encapsulates pygame-based audio operations."""

    @staticmethod
    def init_audio():
        """Initialize the pygame mixer for background and sound effects."""
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(frequency=44100, size=-16, channels=2)
            except pygame.error:
                return False
        return True

    @staticmethod
    def create_background_sound(duration=4.0):
        """Generate a looping ambient background sound effect."""
        if not AudioManager.init_audio():
            return None

        try:
            frequency, _, channels = pygame.mixer.get_init()
            samples = array("h")

            for i in range(int(frequency * duration)):
                t = i / frequency
                envelope = 0.5 * (1 - math.cos(math.pi * t / duration))
                tone = (
                    0.35 * math.sin(2 * math.pi * 110 * t)
                    + 0.20 * math.sin(2 * math.pi * 165 * t)
                    + 0.15 * math.sin(2 * math.pi * 220 * t)
                    + 0.10 * math.sin(2 * math.pi * 330 * t)
                )
                value = int(8000 * envelope * tone)
                for _ in range(channels):
                    samples.append(value)

            return pygame.mixer.Sound(buffer=samples.tobytes())
        except pygame.error:
            return None

    @staticmethod
    def play_background_music(path, loops=-1, volume=0.35, fade_ms=800):
        """Load and play a background music file if available."""
        if not AudioManager.init_audio() or not os.path.exists(path):
            return False

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)
            return True
        except pygame.error:
            return False

    @staticmethod
    def play_background_sound(sound, loops=-1, volume=0.35):
        """Play the generated background sound in a loop."""
        if sound is None:
            return

        try:
            sound.set_volume(volume)
            sound.play(loops=loops, fade_ms=800)
        except pygame.error:
            pass


# Preserve module-level functions expected by existing code
def init_audio():
    return AudioManager.init_audio()


def create_background_sound(duration=4.0):
    return AudioManager.create_background_sound(duration=duration)


def play_background_music(path, loops=-1, volume=0.35, fade_ms=800):
    return AudioManager.play_background_music(path, loops=loops, volume=volume, fade_ms=fade_ms)


def play_background_sound(sound, loops=-1, volume=0.35):
    return AudioManager.play_background_sound(sound, loops=loops, volume=volume)
