"""The transparent, always-on-top window that holds the fox."""
import math
import random
import time

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QCursor, QGuiApplication, QPainter
from PySide6.QtWidgets import QApplication, QMenu, QWidget

from ..core.brain import JUMP, JUMP_SECONDS, RUN, SLEEP, WALK, Brain
from . import win32_layer as win32
from ..render.voxel_fox import VoxelFox
from .geometry import clamp_position, nearest_area, pick_target

SPEED = {WALK: 60, RUN: 220}   # pixels per second
JUMP_HEIGHT = 48


class FoxWindow(QWidget):
    def __init__(self, renderer=None):
        super().__init__()
        self.renderer = renderer or VoxelFox()
        self.brain = Brain()
        self.rng = random.Random()
        self.target = None         # where it is walking to
        self.menu_open = False
        self.last_state = self.brain.state
        self.facing = 1            # 1 = right, -1 = left
        self.drag_offset = None    # set only while dragging

        self.floating = False      # False = desktop only (default)
        self.user_hidden = False   # hidden from the tray
        self.user32 = win32.load_user32() if win32.IS_WINDOWS else None
        self.float_action = QAction("Float above all windows", self)
        self.float_action.setCheckable(True)
        self.float_action.toggled.connect(self.set_floating)

        self.setWindowFlags(self._flags())
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(self.renderer.width, self.renderer.height)
        self.setCursor(Qt.OpenHandCursor)

        # Re-check the position when monitors or the taskbar change.
        app = QGuiApplication.instance()
        app.screenAdded.connect(self._watch_screen)
        app.screenRemoved.connect(lambda _screen: self.keep_on_screen())
        for screen in app.screens():
            self._watch_screen(screen)

        self.fx = self.fy = 0.0    # where the fox stands (ignores jumping)
        self.hop = 0.0             # height above the ground
        self._start_position()

        self.last_time = time.monotonic()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

        self.guard = QTimer(self)  # repairs what Windows may change
        self.guard.timeout.connect(self.check_layer)
        self.guard.start(500)

    # ---- layering ------------------------------------------------------
    def _flags(self):
        layer = (Qt.WindowStaysOnTopHint if self.floating
                 else Qt.WindowStaysOnBottomHint)
        # Tool: no taskbar button.
        return (Qt.FramelessWindowHint | Qt.Tool
                | Qt.WindowDoesNotAcceptFocus | layer)

    def set_floating(self, floating):
        position = self.pos()
        self.floating = floating
        self.setWindowFlags(self._flags())  # this hides the window
        self.move(position)
        if not self.user_hidden:
            self.show()                     # showEvent applies the layer

    def apply_layer(self):
        if self.user32:
            win32.apply_layer(self.user32, int(self.winId()), self.floating)

    def check_layer(self):
        if self.user_hidden or self.menu_open or self.drag_offset is not None:
            return
        if self.user32:
            hwnd = int(self.winId())
            if not self.user32.IsWindow(hwnd):      # e.g. Explorer restarted
                self.destroy()
                self.setWindowFlags(self._flags())
                self.show()
                return
            if self.isMinimized() or not self.user32.IsWindowVisible(hwnd):
                self.showNormal()
                self.apply_layer()
            elif self.floating:  # games can push other windows above
                win32.set_z(self.user32, hwnd, True)

    def toggle_visible(self):
        self.user_hidden = not self.user_hidden
        self.setVisible(not self.user_hidden)

    def showEvent(self, event):
        super().showEvent(event)
        self.apply_layer()

    def nativeEvent(self, event_type, message):
        """A click must never activate (and so raise) the fox."""
        if self.user32:
            msg = win32.wintypes.MSG.from_address(int(message))
            if msg.message == win32.WM_MOUSEACTIVATE:
                return True, win32.MA_NOACTIVATE
        return False, 0

    # ---- screens -------------------------------------------------------
    def _watch_screen(self, screen):
        screen.availableGeometryChanged.connect(lambda _r: self.keep_on_screen())

    def _areas(self):
        """Usable area of each monitor (taskbar excluded)."""
        return [s.availableGeometry().getRect() for s in QGuiApplication.screens()]

    def _start_position(self):
        """Bottom-right corner of the main monitor."""
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move_clamped(area.right() - self.width() - 40,
                          area.bottom() - self.height(), area.getRect())

    def move_clamped(self, x, y, area):
        """Put the fox's feet at (x, y), lifted by the current hop."""
        size = (self.width(), self.height())
        self.fx, self.fy = clamp_position(x, y, *size, area)
        self.move(*(round(v) for v in clamp_position(
            self.fx, self.fy - self.hop, *size, area)))

    def current_area(self):
        return nearest_area(self.fx + self.width() / 2,
                            self.fy + self.height() / 2, self._areas())

    def keep_on_screen(self):
        if self._areas():
            self.move_clamped(self.fx, self.fy, self.current_area())

    # ---- behaviour -----------------------------------------------------
    def tick(self):
        now = time.monotonic()
        dt = min(now - self.last_time, 0.25)
        self.last_time = now
        if (self.user_hidden or self.drag_offset is not None
                or self.menu_open) or not self._areas():
            return
        self.brain.update(dt)
        state = self.brain.state
        if state != self.last_state:
            self._entered(state)
        if self.target:
            self._step(dt)
        if state == JUMP:
            progress = min(self.brain.elapsed / JUMP_SECONDS, 1.0)
            self.hop = JUMP_HEIGHT * math.sin(math.pi * progress)
        else:
            self.hop = 0.0
        self.move_clamped(self.fx, self.fy, self.current_area())
        self.update()
        # Fewer frames when resting saves CPU.
        interval = 33 if state in (WALK, RUN, JUMP) else 100
        if self.timer.interval() != interval:
            self.timer.setInterval(interval)

    def _entered(self, state):
        previous, self.last_state = self.last_state, state
        if state in (WALK, RUN):
            self.target = pick_target(
                self.fx, self.fy, self.width(), self.height(),
                self.current_area(), state == RUN, self.rng)
            self.facing = 1 if self.target[0] >= self.fx else -1
        elif state == JUMP and previous in (WALK, RUN):
            pass  # keep the target: a jump while moving
        else:
            self.target = None

    def _step(self, dt):
        dx, dy = self.target[0] - self.fx, self.target[1] - self.fy
        distance = math.hypot(dx, dy)
        # A jump keeps moving at walking speed.
        travel = SPEED.get(self.brain.state, SPEED[WALK]) * dt
        if distance <= travel:
            self.fx, self.fy = self.target
            self.target = None
            self.brain.arrived()
        else:
            self.fx += dx / distance * travel
            self.fy += dy / distance * travel

    # ---- drawing -------------------------------------------------------
    def paintEvent(self, _event):
        painter = QPainter(self)
        self.renderer.draw(painter, self.facing, self.brain.state,
                           self.brain.elapsed)
        painter.end()

    # ---- mouse ---------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.hop = 0.0
            self.target = None
            self.drag_offset = event.globalPosition().toPoint() - self.pos()
            self.setCursor(Qt.ClosedHandCursor)
            self.apply_layer()

    def mouseMoveEvent(self, event):
        if self.drag_offset is None:
            return
        mouse = event.globalPosition().toPoint()
        target: QPoint = mouse - self.drag_offset
        if target.x() != self.x():
            self.facing = 1 if target.x() > self.x() else -1
            self.update()
        # Stay on whichever monitor the mouse is on.
        area = nearest_area(mouse.x(), mouse.y(), self._areas())
        self.move_clamped(target.x(), target.y(), area)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_offset = None
            self.brain.interrupt()
            self.setCursor(Qt.OpenHandCursor)
            self.apply_layer()

    def contextMenuEvent(self, _event):
        menu = QMenu()  # no parent, so it cannot raise the fox
        asleep = self.brain.state == SLEEP
        sleep_action = menu.addAction("Wake up" if asleep else "Sleep")
        jump_action = menu.addAction("Jump")
        jump_action.setEnabled(not asleep)
        menu.addAction(self.float_action)
        menu.addSeparator()
        quit_action = menu.addAction("Quit")

        self.menu_open = True
        # Lets a click elsewhere close the menu.
        QTimer.singleShot(0, menu.activateWindow)
        chosen = menu.exec(QCursor.pos())
        self.menu_open = False

        if chosen == sleep_action:
            self.target = None
            self.brain.wake() if asleep else self.brain.sleep_now()
        elif chosen == jump_action:
            self.brain.set_state(JUMP, JUMP_SECONDS)
        elif chosen == quit_action:
            QApplication.quit()
        self.update()
