import os
import sys

from PyQt6.QtCore import QEvent, QThread, Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from launcher import config, launcher_core, mods, versions
from launcher.console import ConsoleWidget
from launcher.executor import MinecraftExecutor
from launcher.music import BackgroundMusic

APP_NAME = "Launcher Nexohosting"
APP_SUBTITLE = "Minecraft • Vanilla · Fabric · Forge"
APP_VERSION = "0.3.0"

STYLE_SHEET = """
QWidget {
    color: #e2e8f0;
    font-family: "Segoe UI", "Inter", "Ubuntu", "DejaVu Sans", sans-serif;
    font-size: 13px;
}
#root {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #080d1a, stop:0.5 #0b1224, stop:1 #111c38);
}
QFrame[card="true"] {
    background-color: rgba(19, 28, 49, 230);
    border: 1px solid #22304d;
    border-radius: 16px;
}
QFrame[card="true"] QLabel {
    background: transparent;
}
QLabel#brandTitle {
    color: #f8fafc;
    font-size: 22px;
    font-weight: 800;
}
QLabel#brandSubtitle {
    color: #8ea3c7;
    font-size: 12px;
}
QLabel#brandBadge {
    color: #7dd3fc;
    background-color: #0d1a30;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 3px 8px;
    font-size: 10px;
    font-weight: 700;
}
QLabel#sectionTitle {
    color: #7dd3fc;
    font-size: 11px;
    font-weight: 800;
}
QLabel#fieldLabel {
    color: #a9bbd8;
    font-size: 12px;
    font-weight: 600;
}
QLabel#favoriteBadge {
    color: #c4b5fd;
    background-color: #161a38;
    border: 1px solid #2f2b63;
    border-radius: 9px;
    padding: 8px 10px;
    font-size: 12px;
}
QLabel#statusLabel {
    color: #93c5fd;
    font-size: 12px;
    font-weight: 600;
}
QLabel#modsCount {
    color: #8ea3c7;
    font-size: 11px;
    font-weight: 600;
}
QLabel#musicLabel {
    color: #c4b5fd;
    font-size: 11px;
    font-weight: 700;
}
QLineEdit, QComboBox {
    background-color: #0d1528;
    border: 1px solid #2a3a5c;
    border-radius: 10px;
    padding: 9px 12px;
    color: #e8eefc;
    selection-background-color: #1d4ed8;
    selection-color: #ffffff;
    min-height: 20px;
}
QLineEdit:hover, QComboBox:hover {
    border: 1px solid #3b5280;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #38bdf8;
}
QComboBox QAbstractItemView {
    background-color: #0d1528;
    border: 1px solid #2a3a5c;
    selection-background-color: #1d4ed8;
    outline: 0;
    padding: 4px;
}
QPushButton {
    background-color: #1b2844;
    border: 1px solid #2c3f66;
    border-radius: 10px;
    padding: 9px 14px;
    color: #e2e8f0;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #243657;
    border-color: #3b5382;
}
QPushButton:pressed {
    background-color: #16213a;
}
QPushButton:disabled {
    background-color: #151e31;
    border-color: #1f2b44;
    color: #5d6f8f;
}
QPushButton#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #22d3ee, stop:1 #7c3aed);
    border: none;
    color: #061021;
    font-size: 14px;
    font-weight: 800;
    padding: 13px 16px;
}
QPushButton#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #67e8f9, stop:1 #a78bfa);
}
QPushButton#primaryButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #06b6d4, stop:1 #6d28d9);
}
QPushButton#primaryButton:disabled {
    background: #1a2438;
    color: #5d6f8f;
}
QPushButton#dangerButton {
    background-color: #341723;
    border: 1px solid #6b2136;
    color: #fda4af;
}
QPushButton#dangerButton:hover {
    background-color: #481d2d;
    border-color: #9f1239;
}
QPushButton#dangerButton:disabled {
    background-color: #151e31;
    border-color: #1f2b44;
    color: #5d6f8f;
}
QPushButton#miniButton {
    padding: 5px 10px;
    font-size: 11px;
    border-radius: 8px;
}
QPushButton#winButton, QPushButton#winClose {
    background: transparent;
    border: none;
    border-radius: 8px;
    padding: 6px 10px;
    color: #8ea3c7;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#winButton:hover {
    background-color: #1a2742;
    color: #e2e8f0;
}
QPushButton#winClose:hover {
    background-color: #dc2626;
    color: #ffffff;
}
QProgressBar {
    background-color: #0c1426;
    border: 1px solid #1f2d4a;
    border-radius: 8px;
    min-height: 14px;
    max-height: 14px;
    text-align: center;
    color: #cfe0ff;
    font-size: 10px;
    font-weight: 700;
}
QProgressBar::chunk {
    border-radius: 7px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #22d3ee, stop:1 #8b5cf6);
}
QListWidget {
    background-color: #0c1426;
    border: 1px solid #1f2d4a;
    border-radius: 10px;
    padding: 4px;
    color: #e8eefc;
    outline: 0;
}
QListWidget::item {
    padding: 7px 8px;
    border-radius: 6px;
}
QListWidget::item:hover {
    background-color: #16213a;
}
QListWidget::item:selected {
    background-color: #1d4ed8;
    color: #ffffff;
}
QListWidget::item:disabled {
    color: #5d6f8f;
}
QSplitter::handle:vertical {
    background: transparent;
}
QSplitter::handle:vertical:hover {
    background-color: #22304d;
    border-radius: 5px;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #2b3d62;
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


def resource_path(*parts: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def _make_card(title: str) -> tuple[QFrame, QVBoxLayout]:
    card = QFrame()
    card.setProperty("card", True)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 14, 16, 16)
    layout.setSpacing(10)
    title_label = QLabel(title.upper())
    title_label.setObjectName("sectionTitle")
    layout.addWidget(title_label)
    return card, layout


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size_bytes} B"


class ModsListWidget(QListWidget):
    """Lista de mods que aceita arquivos arrastados da pasta do sistema."""

    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DropOnly)
        self.setDropIndicatorShown(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTextElideMode(Qt.TextElideMode.ElideMiddle)

    @staticmethod
    def _local_files(event) -> list[str]:
        mime = event.mimeData()
        if not mime.hasUrls():
            return []
        paths: list[str] = []
        for url in mime.urls():
            if not url.isLocalFile():
                continue
            path = url.toLocalFile()
            if os.path.isfile(path):
                paths.append(path)
        return paths

    def dragEnterEvent(self, event):
        if self._local_files(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if self._local_files(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        paths = self._local_files(event)
        if not paths:
            event.ignore()
            return
        event.acceptProposedAction()
        self.files_dropped.emit(paths)


class InstallThread(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, version, loader):
        super().__init__()
        self.version = version
        self.loader = loader

    def run(self):
        cb = {
            "setStatus": lambda s: self.status.emit(s),
            "setProgress": lambda p: self.progress.emit(p),
            "setMax": lambda m: None,
        }
        try:
            if self.loader == "fabric":
                versions.install_fabric(self.version, cb)
            elif self.loader == "forge":
                versions.install_forge(self.version, cb)
            else:
                versions.install_version(self.version, cb)
            self.status.emit("Instalação concluída!")
        except Exception as e:
            self.failed.emit(str(e))


class LaunchThread(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    ready = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, version, username):
        super().__init__()
        self.version = version
        self.username = username

    def run(self):
        cb = {
            "setStatus": lambda s: self.status.emit(s),
            "setProgress": lambda p: self.progress.emit(p),
            "setMax": lambda m: None,
        }
        try:
            command = launcher_core.build_command(
                self.version, self.username, callback=cb
            )
            self.ready.emit(command)
        except Exception as e:
            self.failed.emit(str(e))


class LauncherWindow(QWidget):
    log_received = pyqtSignal(str)
    exit_received = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setObjectName("root")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(STYLE_SHEET)
        self.resize(1000, 720)
        self.setMinimumSize(860, 620)

        icon_path = resource_path("assets", "logo.png")
        if os.path.isfile(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self._background = QPixmap(resource_path("assets", "background.jpg"))
        self._background_cache = None
        self._background_cache_size = None

        self.config = config.load_config()
        self._playing = False

        self.log_received.connect(self._on_log)
        self.exit_received.connect(self._on_exit)
        self.executor = MinecraftExecutor(
            on_log=self.log_received.emit,
            on_exit=self.exit_received.emit,
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 22)
        root.setSpacing(16)

        root.addLayout(self._build_header())

        body = QHBoxLayout()
        body.setSpacing(16)

        left_widget = QWidget()
        left_widget.setFixedWidth(370)
        left_col = QVBoxLayout(left_widget)
        left_col.setContentsMargins(0, 0, 0, 0)
        left_col.setSpacing(14)
        left_col.addWidget(self._build_account_card())
        left_col.addWidget(self._build_game_card())
        left_col.addWidget(self._build_actions_card())
        left_col.addStretch()

        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(14)
        right_col.addWidget(self._build_status_card())
        right_col.addWidget(self._build_work_area(), 1)

        body.addWidget(left_widget)
        body.addLayout(right_col, 1)
        root.addLayout(body, 1)

        self.load_versions()
        self.refresh_favorite_label()
        self.refresh_mods()
        self._set_playing(False)
        self._setup_music()

    def _build_header(self) -> QHBoxLayout:
        header = QHBoxLayout()
        header.setSpacing(12)

        self.logo_label = QLabel()
        icon_path = resource_path("assets", "logo.png")
        pixmap = QPixmap(icon_path)
        if not pixmap.isNull():
            self.logo_label.setPixmap(
                pixmap.scaled(
                    52,
                    52,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        self.logo_label.setFixedSize(52, 52)
        header.addWidget(self.logo_label)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        brand_title = QLabel(APP_NAME)
        brand_title.setObjectName("brandTitle")
        title_row.addWidget(brand_title)

        badge = QLabel(f"v{APP_VERSION}")
        badge.setObjectName("brandBadge")
        title_row.addWidget(badge, 0, Qt.AlignmentFlag.AlignVCenter)
        title_row.addStretch()
        title_col.addLayout(title_row)

        subtitle = QLabel(APP_SUBTITLE)
        subtitle.setObjectName("brandSubtitle")
        title_col.addWidget(subtitle)
        header.addLayout(title_col)
        header.addStretch()

        self.btn_minimize = QPushButton("Minimizar")
        self.btn_minimize.setObjectName("winButton")
        self.btn_minimize.clicked.connect(self.showMinimized)
        header.addWidget(self.btn_minimize)

        self.btn_fullscreen = QPushButton("Tela cheia")
        self.btn_fullscreen.setObjectName("winButton")
        self.btn_fullscreen.clicked.connect(self.toggle_fullscreen)
        header.addWidget(self.btn_fullscreen)

        self.btn_close = QPushButton("Fechar")
        self.btn_close.setObjectName("winClose")
        self.btn_close.clicked.connect(self.close)
        header.addWidget(self.btn_close)

        return header

    def _build_account_card(self) -> QFrame:
        card, layout = _make_card("Conta")

        nick_label = QLabel("Nickname")
        nick_label.setObjectName("fieldLabel")
        layout.addWidget(nick_label)

        self.username = QLineEdit(self.config["nickname"])
        self.username.setPlaceholderText(config.DEFAULT_NICKNAME)
        self.username.editingFinished.connect(self._persist_nickname)
        layout.addWidget(self.username)
        return card

    def _build_game_card(self) -> QFrame:
        card, layout = _make_card("Jogo")

        selectors = QHBoxLayout()
        selectors.setSpacing(10)

        version_col = QVBoxLayout()
        version_col.setSpacing(6)
        version_label = QLabel("Versão")
        version_label.setObjectName("fieldLabel")
        version_col.addWidget(version_label)

        self.version_box = QComboBox()
        version_col.addWidget(self.version_box)
        selectors.addLayout(version_col, 1)

        loader_col = QVBoxLayout()
        loader_col.setSpacing(6)
        loader_label = QLabel("Modloader")
        loader_label.setObjectName("fieldLabel")
        loader_col.addWidget(loader_label)

        self.loader_box = QComboBox()
        self.loader_box.addItem("Vanilla", "vanilla")
        self.loader_box.addItem("Fabric", "fabric")
        self.loader_box.addItem("Forge", "forge")
        loader_col.addWidget(self.loader_box)
        selectors.addLayout(loader_col, 1)

        layout.addLayout(selectors)

        self.favorite_label = QLabel()
        self.favorite_label.setObjectName("favoriteBadge")
        layout.addWidget(self.favorite_label)

        self.btn_save_default = QPushButton("★  Salvar como padrão")
        self.btn_save_default.clicked.connect(self.save_default)
        layout.addWidget(self.btn_save_default)
        return card

    def _build_actions_card(self) -> QFrame:
        card, layout = _make_card("Ações")

        self.btn_launch = QPushButton("▶  Jogar selecionada")
        self.btn_launch.setObjectName("primaryButton")
        self.btn_launch.clicked.connect(self.play)
        layout.addWidget(self.btn_launch)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.btn_play_saved = QPushButton("Jogar padrão")
        self.btn_play_saved.clicked.connect(self.play_saved)
        row.addWidget(self.btn_play_saved)

        self.btn_install = QPushButton("Instalar versão")
        self.btn_install.clicked.connect(self.install)
        row.addWidget(self.btn_install)
        layout.addLayout(row)

        self.btn_stop = QPushButton("■  Parar")
        self.btn_stop.setObjectName("dangerButton")
        self.btn_stop.clicked.connect(self.stop)
        self.btn_stop.setEnabled(False)
        layout.addWidget(self.btn_stop)
        return card

    def _build_status_card(self) -> QFrame:
        card, layout = _make_card("Status")

        self.status = QLabel("Pronto.")
        self.status.setObjectName("statusLabel")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

        music_row = QHBoxLayout()
        music_row.setSpacing(8)

        self.music_label = QLabel("♪ Música: carregando...")
        self.music_label.setObjectName("musicLabel")
        self.music_label.setToolTip("Música de fundo do launcher")
        music_row.addWidget(self.music_label, 1)

        self.btn_music_toggle = QPushButton("Pausar")
        self.btn_music_toggle.setObjectName("miniButton")
        self.btn_music_toggle.clicked.connect(self.toggle_music)
        music_row.addWidget(self.btn_music_toggle)

        self.btn_music_next = QPushButton("Próxima")
        self.btn_music_next.setObjectName("miniButton")
        self.btn_music_next.clicked.connect(self.next_music)
        music_row.addWidget(self.btn_music_next)
        layout.addLayout(music_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        return card

    def _setup_music(self):
        self._music = BackgroundMusic(self)
        self._music.track_changed.connect(self._on_music_track)
        self._music.state_changed.connect(self._on_music_state)
        self._music.failed.connect(self._on_music_error)
        if not self._music.has_tracks():
            self.music_label.setText("♪ Nenhuma música encontrada")
            self.music_label.setToolTip(
                "Coloque arquivos de áudio em ~/.minecraft/music"
            )
            self.btn_music_toggle.setEnabled(False)
            self.btn_music_next.setEnabled(False)
            return
        self._on_music_track(self._music.current_title())
        self._on_music_state(False)
        self._music.start()

    def _on_music_track(self, title: str):
        if title:
            self.music_label.setText(f"♪ {title}")
            self.music_label.setToolTip(f"Música: {title}")
        else:
            self.music_label.setText("♪ Música indisponível")

    def _on_music_state(self, playing: bool):
        self.btn_music_toggle.setText("Pausar" if playing else "Tocar")

    def _on_music_error(self, message: str):
        self.music_label.setText("♪ Música indisponível")
        self.music_label.setToolTip(message)
        self.btn_music_toggle.setEnabled(False)
        self.btn_music_next.setEnabled(False)

    def toggle_music(self):
        self._music.toggle()

    def next_music(self):
        self._music.next_track()

    def _build_mods_card(self) -> QFrame:
        card, layout = _make_card("Mods")

        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.btn_add_mods = QPushButton("Adicionar mods")
        self.btn_add_mods.clicked.connect(self.choose_mods)
        toolbar.addWidget(self.btn_add_mods)

        self.btn_open_mods = QPushButton("Abrir pasta")
        self.btn_open_mods.clicked.connect(self.open_mods_folder)
        toolbar.addWidget(self.btn_open_mods)

        self.btn_refresh_mods = QPushButton("Atualizar")
        self.btn_refresh_mods.clicked.connect(self.refresh_mods)
        toolbar.addWidget(self.btn_refresh_mods)

        toolbar.addStretch()

        self.mods_count = QLabel()
        self.mods_count.setObjectName("modsCount")
        self.mods_count.setToolTip(f"Pasta: {mods.get_mods_dir()}")
        toolbar.addWidget(self.mods_count)
        layout.addLayout(toolbar)

        self.mods_list = ModsListWidget()
        self.mods_list.setToolTip(
            f"Arraste arquivos .jar para cá\nPasta: {mods.get_mods_dir()}"
        )
        self.mods_list.files_dropped.connect(self._add_mod_files)
        layout.addWidget(self.mods_list, 1)
        return card

    def _build_work_area(self) -> QSplitter:
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setHandleWidth(12)
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(self._build_mods_card())
        splitter.addWidget(self._build_console_card())
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([260, 320])
        return splitter

    def _build_console_card(self) -> QFrame:
        card, layout = _make_card("Console")

        self.console = ConsoleWidget()
        layout.addWidget(self.console, 1)

        input_row = QHBoxLayout()
        input_row.setSpacing(10)

        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Comando pro Minecraft (ex: /help)")
        self.cmd_input.returnPressed.connect(self.send_command)
        input_row.addWidget(self.cmd_input, 1)

        self.btn_send = QPushButton("Enviar")
        self.btn_send.clicked.connect(self.send_command)
        input_row.addWidget(self.btn_send)
        layout.addLayout(input_row)
        return card

    def refresh_mods(self):
        self.mods_list.clear()
        try:
            entries = mods.list_mods()
        except OSError as error:
            self.mods_count.setText("erro")
            placeholder = QListWidgetItem(
                f"Não foi possível ler a pasta de mods: {error}"
            )
            placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
            self.mods_list.addItem(placeholder)
            return

        if not entries:
            placeholder = QListWidgetItem(
                "Nenhum mod ainda — arraste arquivos .jar aqui."
            )
            placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
            placeholder.setToolTip(f"Pasta: {mods.get_mods_dir()}")
            self.mods_list.addItem(placeholder)
        else:
            for entry in entries:
                item = QListWidgetItem(
                    f"{entry['name']}  ·  {_format_size(entry['size'])}"
                )
                item.setToolTip(entry["path"])
                item.setData(Qt.ItemDataRole.UserRole, entry["path"])
                self.mods_list.addItem(item)

        count = len(entries)
        self.mods_count.setText(
            f"{count} arquivo" if count == 1 else f"{count} arquivos"
        )

    def choose_mods(self):
        try:
            mods.ensure_mods_dir()
        except OSError as error:
            QMessageBox.critical(
                self, "Erro", f"Não foi possível criar a pasta de mods: {error}"
            )
            return

        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Adicionar mods",
            os.path.expanduser("~"),
            "Mods do Minecraft (*.jar);;Todos os arquivos (*)",
        )
        if file_paths:
            self._add_mod_files(file_paths)

    def _add_mod_files(self, paths: list[str]):
        files = [path for path in paths if os.path.isfile(path)]
        if not files:
            QMessageBox.information(
                self, "Mods", "Selecione arquivos de mod para adicionar."
            )
            return

        conflicts = mods.find_conflicts(files)
        overwrite = False
        if conflicts:
            listed = "\n".join(f"• {name}" for name in sorted(set(conflicts)))
            reply = QMessageBox.question(
                self,
                "Substituir mods",
                "Estes arquivos já existem na pasta mods:\n\n"
                f"{listed}\n\nDeseja substituí-los?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                overwrite = True
            else:
                conflicted = set(conflicts)
                files = [
                    path
                    for path in files
                    if os.path.basename(path) not in conflicted
                ]
                if not files:
                    self.status.setText("Nenhum mod adicionado.")
                    return

        try:
            copied = mods.add_mods(files, overwrite=overwrite)
        except OSError as error:
            QMessageBox.critical(
                self,
                "Erro",
                f"Não foi possível copiar os mods para {mods.get_mods_dir()}: {error}",
            )
            return

        self.refresh_mods()
        if not copied:
            self.status.setText("Nenhum mod novo adicionado.")
            return
        if len(copied) == 1:
            message = f"Mod adicionado: {copied[0]}"
        else:
            message = f"{len(copied)} mods adicionados à pasta mods."
        if conflicts and not overwrite:
            message += (
                f" ({len(set(conflicts))} já existente(s) não substituído(s))"
            )
        self.status.setText(message)

    def open_mods_folder(self):
        try:
            folder = mods.ensure_mods_dir()
        except OSError as error:
            QMessageBox.critical(
                self, "Erro", f"Não foi possível criar a pasta de mods: {error}"
            )
            return

        if not QDesktopServices.openUrl(QUrl.fromLocalFile(folder)):
            QMessageBox.warning(
                self,
                "Abrir pasta",
                "Não foi possível abrir o gerenciador de arquivos.\n"
                f"Pasta: {folder}",
            )

    def load_versions(self):
        try:
            version_ids = [
                v["id"] for v in versions.get_available_versions(only_release=True)
            ]
        except Exception as e:
            version_ids = []
            QMessageBox.critical(self, "Erro", f"Falha ao carregar versões: {e}")

        favorite_version = self.config.get("favorite_version")
        if favorite_version and favorite_version not in version_ids:
            version_ids.insert(0, favorite_version)

        self.version_box.addItems(version_ids)
        self._select_saved_options()

    def _select_saved_options(self):
        """Pré-seleciona a versão e o modloader salvos como padrão."""
        favorite_version = self.config.get("favorite_version")
        if favorite_version:
            index = self.version_box.findText(favorite_version)
            if index >= 0:
                self.version_box.setCurrentIndex(index)

        loader = self.config.get("favorite_loader", config.DEFAULT_LOADER)
        index = self.loader_box.findData(loader)
        if index >= 0:
            self.loader_box.setCurrentIndex(index)

    def save_default(self):
        version = self.version_box.currentText()
        if not version:
            QMessageBox.information(
                self, "Salvar padrão", "Escolha uma versão antes de salvar."
            )
            return

        loader = self.loader_box.currentData() or config.DEFAULT_LOADER
        self._persist_nickname()
        self.config["favorite_version"] = version
        self.config["favorite_loader"] = loader
        try:
            config.save_config(self.config)
        except OSError as e:
            QMessageBox.critical(
                self, "Erro", f"Não foi possível salvar as preferências: {e}"
            )
            return

        self.refresh_favorite_label()
        self._set_playing(self._playing)
        loader_name = config.LOADER_LABELS.get(loader, loader)
        self.status.setText(f"Padrão salvo: {version} ({loader_name})")

    def refresh_favorite_label(self):
        favorite_version = self.config.get("favorite_version")
        if not favorite_version:
            self.favorite_label.setText("Padrão salvo: nenhum")
            return
        loader = self.config.get("favorite_loader", config.DEFAULT_LOADER)
        loader_name = config.LOADER_LABELS.get(loader, loader)
        self.favorite_label.setText(
            f"Padrão salvo: {favorite_version} ({loader_name})"
        )

    def _persist_nickname(self):
        nickname = self.username.text().strip() or config.DEFAULT_NICKNAME
        if nickname == self.config.get("nickname"):
            return nickname
        self.config["nickname"] = nickname
        try:
            config.save_config(self.config)
        except OSError:
            pass
        return nickname

    def _set_playing(self, running: bool):
        self._playing = running
        has_favorite = bool(self.config.get("favorite_version"))
        self.btn_launch.setEnabled(not running)
        self.btn_play_saved.setEnabled(not running and has_favorite)

    def install(self):
        version = self.version_box.currentText()
        loader = self.loader_box.currentData()
        loader_name = config.LOADER_LABELS.get(loader, loader)
        self.status.setText(f"Instalando {loader_name} {version}...")
        self.thread = InstallThread(version, loader)
        self.thread.status.connect(self.status.setText)
        self.thread.progress.connect(self.progress.setValue)
        self.thread.failed.connect(lambda m: QMessageBox.critical(self, "Erro", m))
        self.thread.start()

    def play(self):
        version = self.version_box.currentText()
        if not version:
            QMessageBox.information(
                self, "Jogar", "Escolha uma versão antes de jogar."
            )
            return
        self._start_play(version, self.loader_box.currentData())

    def play_saved(self):
        version = self.config.get("favorite_version")
        if not version:
            QMessageBox.information(
                self,
                "Jogar padrão",
                "Nenhuma versão padrão salva. Selecione uma versão e clique em "
                "'Salvar como padrão'.",
            )
            return
        loader = self.config.get("favorite_loader", config.DEFAULT_LOADER)
        self._start_play(version, loader)

    def _start_play(self, version, loader):
        username = self._persist_nickname()
        try:
            loader = loader or config.DEFAULT_LOADER
            game_version = version
            if loader == "fabric":
                game_version = versions.get_installed_fabric_version(version)
                if game_version is None:
                    QMessageBox.information(
                        self,
                        "Fabric não instalado",
                        "Instale o perfil Fabric dessa versão antes de jogar.",
                    )
                    return
            elif loader == "forge":
                game_version = versions.get_installed_forge_version(version)
                if game_version is None:
                    QMessageBox.information(
                        self,
                        "Forge não instalado",
                        "Instale o perfil Forge dessa versão antes de jogar.",
                    )
                    return
            self.status.setText("Preparando o Java e o Minecraft...")
            self._set_playing(True)
            self.launch_thread = LaunchThread(game_version, username)
            self.launch_thread.status.connect(self.status.setText)
            self.launch_thread.progress.connect(self.progress.setValue)
            self.launch_thread.ready.connect(self._on_launch_ready)
            self.launch_thread.failed.connect(self._on_launch_failed)
            self.launch_thread.start()
        except Exception as e:
            QMessageBox.critical(self, "Erro", str(e))
            self._set_playing(False)

    def _on_launch_ready(self, command):
        try:
            self.executor.start(command)
            self.status.setText("Minecraft rodando...")
            self._set_playing(True)
            self.btn_stop.setEnabled(True)
            self.console.append_line(f"$ {' '.join(command[:3])} ...")
        except Exception as e:
            QMessageBox.critical(self, "Erro", str(e))
            self._set_playing(False)

    def _on_launch_failed(self, message: str):
        QMessageBox.critical(self, "Erro", message)
        self.status.setText("Pronto.")
        self._set_playing(False)
        self.btn_stop.setEnabled(False)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.btn_fullscreen.setText("Tela cheia")
        else:
            self.showFullScreen()
            self.btn_fullscreen.setText("Restaurar")

    def stop(self):
        self.executor.stop()
        self.console.append_line("[launcher] encerrando processo...")

    def send_command(self):
        text = self.cmd_input.text().strip()
        if not text:
            return
        try:
            self.executor.send_command(text)
            self.console.append_line(f"> {text}")
            self.cmd_input.clear()
        except Exception as e:
            self.console.append_line(f"[erro] {e}")

    def _on_log(self, line: str):
        self.console.append_line(line)

    def _on_exit(self, code: int):
        self.console.append_line(f"[launcher] processo finalizado (código {code})")
        self.status.setText("Minecraft fechado.")
        self._set_playing(False)
        self.btn_stop.setEnabled(False)

    def closeEvent(self, event):
        self._persist_nickname()
        if hasattr(self, "_music"):
            self._music.stop()
        super().closeEvent(event)

    def paintEvent(self, event):
        if self._background.isNull():
            super().paintEvent(event)
            return

        if (
            self._background_cache is None
            or self._background_cache_size != self.size()
        ):
            self._background_cache = self._background.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._background_cache_size = self.size()

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        scaled = self._background_cache
        x = (self.width() - scaled.width()) // 2
        y = (self.height() - scaled.height()) // 2
        painter.drawPixmap(x, y, scaled)
        painter.fillRect(self.rect(), QColor(5, 10, 22, 165))
        painter.end()

    def changeEvent(self, event):
        super().changeEvent(event)
        if (
            event.type() == QEvent.Type.ActivationChange
            and self.isActiveWindow()
            and hasattr(self, "mods_list")
        ):
            self.refresh_mods()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    icon_path = resource_path("assets", "logo.png")
    if os.path.isfile(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    w = LauncherWindow()
    w.show()
    sys.exit(app.exec())
