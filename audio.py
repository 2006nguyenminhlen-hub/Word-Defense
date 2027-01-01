import os
import pygame

SOUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sfx = {}
        self.current_bgm = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
        except pygame.error:
            self.enabled = False

        if self.enabled:
            self._load_sfx("click", "click.wav", 0.5)
            self._load_sfx("correct", "correct.mp3", 0.7)
            self._load_sfx("wrong", "wrong.mp3", 0.6)
            self._load_sfx("hit", "hit.wav", 0.8)
            self._load_sfx("freeze", "freeze.wav", 0.7)
            self._load_sfx("emp", "emp.wav", 0.8)
            self._load_sfx("gameover", "gameover.mp3", 0.7)

    def _load_sfx(self, name, filename, volume=0.7):
        path = os.path.join(SOUND_DIR, filename)
        if os.path.isfile(path):
            try:
                snd = pygame.mixer.Sound(path)
                snd.set_volume(volume)
                self.sfx[name] = snd
            except pygame.error:
                pass

    def play(self, name):
        if not self.enabled or self.muted:
            return
        snd = self.sfx.get(name)
        if snd:
            snd.play()

    def play_bgm(self, filename="bgm.wav", volume=0.35):
        if not self.enabled or self.current_bgm == filename:
            return
        path = os.path.join(SOUND_DIR, filename)
        if os.path.isfile(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(0.0 if self.muted else volume)
                pygame.mixer.music.play(-1)
                self.current_bgm = filename
            except pygame.error:
                pass

    def toggle_mute(self):
        self.muted = not self.muted
        if self.enabled:
            pygame.mixer.music.set_volume(0.0 if self.muted else 0.35)
        return self.muted
    def pause_bgm(self):
        if self.enabled:
            pygame.mixer.music.pause()

    def unpause_bgm(self):
        if self.enabled and not self.muted:
            pygame.mixer.music.unpause()