"""Blocky pixel-art fox on a 36 x 32 grid; each cell is 4 x 4 pixels."""
from PySide6.QtGui import QColor, QPainter

from .base import FoxRenderer

CELL = 4
ORANGE = QColor("#E07A2A")
LIGHT = QColor("#F39A45")
SHADE = QColor("#B55A1B")
WHITE = QColor("#F7F1E6")
GREY = QColor("#CFC6B8")
DARK = QColor("#33211B")
ZCOL = QColor("#8FD0FF")


def box(p, x, y, w, h, colour):
    p.fillRect(x * CELL, y * CELL, w * CELL, h * CELL, colour)


def block(p, x, y, w, h):
    """An orange block: light top edge, shaded bottom edge."""
    box(p, x, y, w, h, ORANGE)
    box(p, x, y, w, 1, LIGHT)
    box(p, x, y + h - 1, w, 1, SHADE)


class VoxelFox(FoxRenderer):
    def draw(self, painter: QPainter, facing: int, state: str, t: float) -> None:
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, False)
        if facing < 0:
            painter.translate(self.width, 0)
            painter.scale(-1, 1)
        if state == "sleep":
            self._sleeping(painter, t)
        else:
            self._upright(painter, state, t)
        painter.restore()
        if state == "sleep":  # drawn unmirrored so the Z is never backwards
            self._zzz(painter, facing, t)

    def _upright(self, p, state, t):
        bob = 0           # moves body and head, not the feet
        tail_y = 18
        twitch = state == "idle" and t % 3.5 > 3.2
        blink = state == "idle" and t % 4.0 > 3.85
        legs = [(12, 0), (15, 0), (21, 0), (24, 0)]  # (x, lift)
        leg_h = 6

        if state == "idle":
            bob = 1 if t % 2.4 > 1.2 else 0
        elif state in ("walk", "run"):
            fast = state == "run"
            phase = int(t * (14 if fast else 8)) % 4
            swing = (-1, 0, 1, 0)[phase] * (2 if fast else 1)
            lift_a = 2 if phase == 1 else 0
            lift_b = 2 if phase == 3 else 0
            legs = [(12 + swing, lift_a), (15 - swing, lift_b),
                    (21 + swing, lift_b), (24 - swing, lift_a)]
            bob = phase % 2
            tail_y = 15 if fast else 17 + phase % 2
        elif state == "jump":
            leg_h, tail_y = 4, 14

        # Tail and white tip
        block(p, 2, tail_y + bob, 10, 6)
        box(p, 2, tail_y + bob, 4, 6, WHITE)
        box(p, 2, tail_y + bob + 5, 4, 1, GREY)
        # Legs
        for x, lift in legs:
            top = 25
            box(p, x, top, 2, leg_h - lift, SHADE)
            box(p, x, top + leg_h - lift - 2, 2, 3, DARK)
        # Body
        block(p, 11, 18 + bob, 15, 8)
        box(p, 14, 24 + bob, 10, 2, GREY)
        # Ears
        for i, x in enumerate((20, 29)):
            top = 6 if (twitch and i == 0) else 5
            box(p, x, top, 3, 9 - top, ORANGE)
            box(p, x, top, 3, 1, DARK)
            box(p, x + 1, top + 2, 1, 9 - top - 2, DARK)
        # Head
        head = 9 + bob
        block(p, 20, head, 12, 11)
        box(p, 24, head + 8, 8, 3, WHITE)      # cheek
        box(p, 28, head + 6, 7, 5, WHITE)      # muzzle
        box(p, 28, head + 10, 7, 1, GREY)
        box(p, 33, head + 6, 2, 2, DARK)       # nose
        if blink:
            box(p, 27, head + 5, 2, 1, DARK)
        else:
            box(p, 27, head + 3, 2, 3, DARK)
            box(p, 27, head + 3, 1, 1, WHITE)

    def _sleeping(self, p, t):
        breathe = 1 if t % 3.0 > 1.5 else 0
        block(p, 7, 22 - breathe, 19, 10 + breathe)    # body
        for x in (21, 30):                             # ears
            box(p, x, 18, 3, 3, ORANGE)
            box(p, x, 18, 3, 1, DARK)
        block(p, 21, 21, 12, 11)                       # head
        box(p, 28, 27, 7, 5, WHITE)                    # muzzle
        box(p, 33, 27, 2, 2, DARK)
        box(p, 27, 25, 3, 1, DARK)                     # closed eye
        block(p, 4, 27, 19, 5)                         # tail wrapped round
        box(p, 19, 27, 4, 5, WHITE)

    def _zzz(self, p, facing, t):
        head_x = 26 if facing > 0 else 6
        for i in range(2):
            rise = (t * 0.5 + i * 0.5) % 1.0
            x = head_x + int(rise * 3) * facing
            y = 13 - int(rise * 10)
            box(p, x, y, 4, 1, ZCOL)
            box(p, x + 2, y + 1, 1, 1, ZCOL)
            box(p, x + 1, y + 2, 1, 1, ZCOL)
            box(p, x, y + 3, 4, 1, ZCOL)
