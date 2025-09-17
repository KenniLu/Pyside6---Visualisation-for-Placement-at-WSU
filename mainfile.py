import numpy as np
from PySide6.QtWidgets import (QApplication, QLabel, QWidget, QGridLayout, QGraphicsView, QGraphicsScene, QVBoxLayout)
from PySide6.QtWidgets import (QGraphicsPixmapItem, QGraphicsLineItem, QGraphicsPolygonItem)
from PySide6.QtGui import QPixmap, QPainter, QPen, QBrush, QColor, QPolygonF
from PySide6.QtCore import Qt, QPointF, QRectF, QLineF
import sys

# top_left_diagram.py
class TopLeftDiagram(QWidget):
    """
    A self-contained widget showing:
      - a 'captain' image centered on top
      - three 'crew' images in a row near the bottom
      - arrows from captain to each crew item
    Replace placeholder pixmaps with your own images by passing QPixmap objects
    to the constructor.
    """
    def __init__(self, captain_pix=None, crew_pix_list=None, parent=None):
        # __init__ is a constructor, creating 4 objects for the class. 
        super().__init__(parent)

        # Graphics view + scene
        self.view = QGraphicsView()
        self.view.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        self.scene = QGraphicsScene(self)
        self.view.setScene(self.scene)

        # Layout
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        v.addWidget(self.view)

        # store items and arrows
        self.captain_item = None
        self.crew_items = []
        self._arrows = []

        # Accept pixmaps or create placeholders
        if captain_pix is None:
            captain_pix = self.create_placeholder_pixmap("Captain", (140, 140))
        if crew_pix_list is None:
            crew_pix_list = [self.create_placeholder_pixmap(f"C{i+1}", (90, 90)) for i in range(3)]

        # Create graphic items (added once)
        self.captain_item = QGraphicsPixmapItem(captain_pix)
        self.scene.addItem(self.captain_item)

        for pix in crew_pix_list:
            item = QGraphicsPixmapItem(pix)
            self.scene.addItem(item)
            self.crew_items.append(item)

        # initial layout
        self.layout_items()

    def create_placeholder_pixmap(self, text, size=(100, 100), bg="#F3E8FF", fg="#222"):
        w, h = size
        pix = QPixmap(w, h)
        pix.fill(QColor(bg))
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#BFA0E6"))
        pen.setWidth(3)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor("#FFF")))
        painter.drawRoundedRect(2, 2, w-4, h-4, 12, 12)
        painter.setPen(QPen(QColor(fg)))
        font = painter.font()
        font.setPointSize(max(8, int(w/7)))
        painter.setFont(font)
        painter.drawText(pix.rect(), Qt.AlignCenter, text)
        painter.end()
        return pix

    def layout_items(self):
        """Compute positions and draw arrows. Called on init and on resize."""
        # clear old arrows
        for a in self._arrows:
            self.scene.removeItem(a)
        self._arrows.clear()

        w = max(300, self.view.viewport().width())
        h = max(220, self.view.viewport().height())
        self.view.setSceneRect(0, 0, w, h)

        # Sizes (responsive-ish)
        captain_w = int(w * 0.25)
        captain_h = int(h * 0.30)
        crew_w = int(w * 0.16)
        crew_h = int(h * 0.18)

        # scale pixmaps keeping aspect ratio
        if self.captain_item.pixmap() is not None:
            scaled = self.captain_item.pixmap().scaled(captain_w, captain_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.captain_item.setPixmap(scaled)
        for item in self.crew_items:
            if item.pixmap() is not None:
                scaled = item.pixmap().scaled(crew_w, crew_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                item.setPixmap(scaled)

        # positions
        top_margin = int(h * 0.06)
        captain_x = (w - self.captain_item.boundingRect().width()) / 2
        captain_y = top_margin
        self.captain_item.setPos(captain_x, captain_y)

        # crew line Y
        crew_y = h - crew_h - int(h * 0.06)
        gap = int(w * 0.04)
        total_width = len(self.crew_items) * crew_w + (len(self.crew_items)-1) * gap
        start_x = (w - total_width) / 2

        crew_positions = []
        for i, item in enumerate(self.crew_items):
            x = start_x + i * (crew_w + gap)
            item.setPos(x, crew_y)
            crew_positions.append((x, crew_y))

        # draw arrows from captain bottom center to each crew top center
        captain_bottom = QPointF(
            captain_x + self.captain_item.boundingRect().width() / 2,
            captain_y + self.captain_item.boundingRect().height()
        )

        for (x, y), item in zip(crew_positions, self.crew_items):
            crew_top = QPointF(x + item.boundingRect().width() / 2, y)
            self._draw_arrow(captain_bottom, crew_top)

    def _draw_arrow(self, p1: QPointF, p2: QPointF, color=QColor("#333")):
        """Draw a line with an arrowhead from p1 to p2 onto the scene."""
        # main line
        pen = QPen(color)
        pen.setWidth(2)
        line = QGraphicsLineItem(QLineF(p1, p2))
        line.setPen(pen)
        self.scene.addItem(line)
        self._arrows.append(line)

        # arrow head (triangle)
        angle = math.atan2(p2.y() - p1.y(), p2.x() - p1.x())
        arrow_size = max(8, min(14, int(self.view.width() * 0.02)))
        p3 = QPointF(p2.x() - arrow_size * math.cos(angle - math.pi / 6),
                     p2.y() - arrow_size * math.sin(angle - math.pi / 6))
        p4 = QPointF(p2.x() - arrow_size * math.cos(angle + math.pi / 6),
                     p2.y() - arrow_size * math.sin(angle + math.pi / 6))

        polygon = QPolygonF([p2, p3, p4])
        arrow_item = QGraphicsPolygonItem(polygon)
        arrow_item.setBrush(QBrush(color))
        arrow_item.setPen(Qt.NoPen)
        self.scene.addItem(arrow_item)
        self._arrows.append(arrow_item)

    def resizeEvent(self, event):
        # keep everything in place when widget/view resizes
        super().resizeEvent(event)
        self.view.setSceneRect(0, 0, max(300, self.view.width()), max(220, self.view.height()))
        self.layout_items()

# Minimal main window to demonstrate the TopLeftDiagram inside a 2x2 grid
class DemoWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PySide6 Dashboard - Top Left Demo")
        grid = QGridLayout(self)

        # top-left: our diagram
        top_left = TopLeftDiagram()
        grid.addWidget(top_left, 0, 0)

        # placeholders for other quadrants
        grid.addWidget(QLabel("Top Right (placeholder)"), 0, 1)
        grid.addWidget(QLabel("Bottom Left (placeholder)"), 1, 0)
        grid.addWidget(QLabel("Bottom Right (placeholder)"), 1, 1)

        self.setLayout(grid)
        self.resize(900, 600)

if __name__ == "__main__":
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    w = DemoWindow()
    w.show()
    app.exec()