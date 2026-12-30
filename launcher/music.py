"""
Música de fundo do launcher:
- Procura faixas em ~/.minecraft/music (usuário) ou assets/music (embutidas)
- Toca a playlist em loop usando QtMultimedia
"""

import os
import sys

from PyQt6.QtCore import QObject, QUrl, pyqtSignal
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer

AUDIO_EXTENSIONS = (".mp3", ".ogg", ".wav", ".flac", ".m4a", ".opus")
USER_MUSIC_DIR = os.path.expanduser("~/.minecraft/music")
DEFAULT_VOLUME = 0.35


def get_bundled_music_dir() -> str:
    base = getattr(
        sys,
        "_MEIPASS",
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    )
    return os.path.join(base, "assets", "music")


def _list_tracks(directory: str) -> list[str]:
    if not os.path.isdir(directory):
        return []
    names = [
        name
        for name in os.listdir(directory)
        if name.lower().endswith(AUDIO_EXTENSIONS)
        and os.path.isfile(os.path.join(directory, name))
    ]
    return [
        os.path.join(directory, name)
        for name in sorted(names, key=str.lower)
    ]


def find_tracks() -> list[str]:
    """Retorna as músicas do usuário, ou as embutidas se não houver nenhuma."""
    for directory in (USER_MUSIC_DIR, get_bundled_music_dir()):
        tracks = _list_tracks(directory)
        if tracks:
            return tracks
    return []


def track_title(path: str) -> str:
    name = os.path.splitext(os.path.basename(path))[0]
    return name.replace("_", " ").strip() or os.path.basename(path)


class BackgroundMusic(QObject):
    track_changed = pyqtSignal(str)
    state_changed = pyqtSignal(bool)
    failed = pyqtSignal(str)

    def __init__(self, parent=None, tracks: list[str] | None = None):
        super().__init__(parent)
        self.tracks = list(tracks) if tracks is not None else find_tracks()
        self.index = 0
        self._error_streak = 0
        self._want_playing = False
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.audio_output.setVolume(DEFAULT_VOLUME)
        self.player.setAudioOutput(self.audio_output)
        self.player.mediaStatusChanged.connect(self._on_status)
        self.player.errorOccurred.connect(self._on_error)
        self.player.playbackStateChanged.connect(self._on_playback_state)

    def has_tracks(self) -> bool:
        return bool(self.tracks)

    def current_title(self) -> str:
        if not self.tracks:
            return ""
        return track_title(self.tracks[self.index])

    def start(self):
        if not self.tracks:
            return
        self._error_streak = 0
        self._want_playing = True
        self._play_index(self.index)

    def toggle(self):
        if not self.tracks:
            return
        if self._want_playing:
            self._want_playing = False
            self.player.pause()
            self.state_changed.emit(False)
        else:
            self._want_playing = True
            self._error_streak = 0
            if self.player.source().isEmpty():
                self._play_index(self.index)
            else:
                self.player.play()

    def next_track(self):
        if not self.tracks:
            return
        self._error_streak = 0
        self._want_playing = True
        self._play_index(self.index + 1)

    def stop(self):
        self._want_playing = False
        self.player.stop()

    def _play_index(self, index: int):
        if not self.tracks:
            return
        self.index = index % len(self.tracks)
        path = self.tracks[self.index]
        self.player.setSource(QUrl.fromLocalFile(path))
        self.track_changed.emit(track_title(path))
        self.player.play()

    def _on_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self._play_index(self.index + 1)

    def _on_playback_state(self, state):
        playing = state == QMediaPlayer.PlaybackState.PlayingState
        if playing and not self._want_playing:
            # O carregamento assíncrono pode iniciar a reprodução após o
            # usuário já ter pausado; reaplica a pausa.
            self.player.pause()
            self.state_changed.emit(False)
            return
        if playing:
            self._error_streak = 0
        self.state_changed.emit(playing)

    def _on_error(self, error, error_string=""):
        if error == QMediaPlayer.Error.NoError:
            return
        self._error_streak += 1
        if not self.tracks or self._error_streak >= len(self.tracks):
            self.failed.emit(
                error_string or "Não foi possível reproduzir as músicas."
            )
            return
        self.index = (self.index + 1) % len(self.tracks)
        path = self.tracks[self.index]
        self.player.setSource(QUrl.fromLocalFile(path))
        self.track_changed.emit(track_title(path))
        self.player.play()
