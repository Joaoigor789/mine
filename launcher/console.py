from PyQt6.QtWidgets import QPlainTextEdit
from PyQt6.QtGui import QFont


class ConsoleWidget(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Monospace", 9))
        self.setMaximumBlockCount(5000)
        self.setStyleSheet(
            "QPlainTextEdit {"
            " background-color: #070c18;"
            " color: #8ff0b0;"
            " border: 1px solid #1e2f52;"
            " border-radius: 10px;"
            " padding: 8px;"
            " selection-background-color: #1d4ed8;"
            " selection-color: #ffffff;"
            "}"
        )

    def append_line(self, line: str):
        self.appendPlainText(line)
        # auto-scroll
        sb = self.verticalScrollBar()
        sb.setValue(sb.maximum())
