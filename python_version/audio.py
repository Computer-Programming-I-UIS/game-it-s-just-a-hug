import math
import os

import pygame


class AudioManager:
    fade_duration = 2500

    def __init__(self):
        sounds_path = os.path.join("..", "shared_files", "data", "sounds")
        self.button_sound = pygame.mixer.Sound(
            os.path.join(sounds_path, "pcmouseclick2.mp3")
        )
        self.button_sound.set_volume(self._gain_to_volume(-20))
        self.explosion_sound = pygame.mixer.Sound(
            os.path.join(sounds_path, "explosion.mp3")
        )
        self.explosion_sound.set_volume(self._gain_to_volume(-5))

        self.tracks = {}
        for name, filename in (
            ("title", "8bit-Smooth_Presentation_-_David_Fesliyan.mp3"),
            ("game", "Never_Surrender.mp3"),
        ):
            self.tracks[name] = {
                "sound": pygame.mixer.Sound(os.path.join(sounds_path, filename)),
                "channel": pygame.mixer.Channel(len(self.tracks)),
                "gain": -40.0,
                "target": -40.0,
                "fade_start_gain": -40.0,
                "fade_started_at": 0,
                "playing": False,
                "paused": False,
                "active": False,
            }

        self.hovered_controls = set()

    @staticmethod
    def _gain_to_volume(gain):
        return math.pow(10, gain / 20)

    def update(self, scene):
        if scene in ("T", "I", "M", "C", "H"):
            self._request_track("title", True, -15)
            self._request_track("game", False, -40)
        elif scene == "G":
            self._request_track("title", False, -40)
            self._request_track("game", True, -20)
        else:
            self._request_track("title", False, -40)
            self._request_track("game", False, -40)

        now = pygame.time.get_ticks()
        for track in self.tracks.values():
            if not track["playing"]:
                continue

            progress = min(
                (now - track["fade_started_at"]) / self.fade_duration,
                1.0,
            )
            track["gain"] = track["fade_start_gain"] + (
                track["target"] - track["fade_start_gain"]
            ) * progress
            track["channel"].set_volume(self._gain_to_volume(track["gain"]))

            if progress == 1.0 and not track["active"]:
                track["channel"].pause()
                track["playing"] = False
                track["paused"] = True

    def _request_track(self, name, active, target):
        track = self.tracks[name]
        channel = track["channel"]

        if active and not track["playing"]:
            if track["paused"]:
                channel.unpause()
            else:
                channel.play(track["sound"], loops=-1)
                channel.set_volume(self._gain_to_volume(track["gain"]))
            track["playing"] = True
            track["paused"] = False

        track["active"] = active
        if target != track["target"]:
            track["fade_start_gain"] = track["gain"]
            track["target"] = target
            track["fade_started_at"] = pygame.time.get_ticks()

    def play_button(self):
        if self.button_sound.play() is None:
            raise RuntimeError("No hay un canal de audio disponible para el botón.")

    def play_explosion(self):
        if self.explosion_sound.play() is None:
            raise RuntimeError("No hay un canal de audio disponible para la explosión.")

    def hover(self, control, is_hovered):
        if is_hovered and control not in self.hovered_controls:
            self.play_button()
            self.hovered_controls.add(control)
        elif not is_hovered:
            self.hovered_controls.discard(control)
