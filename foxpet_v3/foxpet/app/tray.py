"""System tray icon: the safety net if the fox is ever hard to reach."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


def make_icon(renderer):
    pixmap = QPixmap(renderer.width, renderer.width)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.draw(painter, 1, "idle", 0.0)
    painter.end()
    return QIcon(pixmap)


def create_tray(fox):
    tray = QSystemTrayIcon(make_icon(fox.renderer), fox)
    tray.setToolTip("FoxPet")
    menu = QMenu()
    menu.addAction("Show/Hide", fox.toggle_visible)
    menu.addAction(fox.float_action)   # same checkbox as the fox's own menu
    menu.addSeparator()
    menu.addAction("Quit", QApplication.quit)
    tray.setContextMenu(menu)
    tray.menu = menu                   # keep a reference
    tray.show()
    return tray
