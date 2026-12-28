"""The drawing interface. A sprite-sheet renderer can replace the voxel one."""
from abc import ABC, abstractmethod

from PySide6.QtGui import QPainter


class FoxRenderer(ABC):
    width = 144    # logical pixels
    height = 128

    @abstractmethod
    def draw(self, painter: QPainter, facing: int, state: str, t: float) -> None:
        """facing: 1 right, -1 left. t: seconds spent in this state."""
