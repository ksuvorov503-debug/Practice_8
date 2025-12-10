from __future__ import annotations
from typing import Optional
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QToolBar, QGraphicsView, QGraphicsScene, QFileDialog, QInputDialog
from PyQt6.QtGui import QAction
from PyQt6.QtGui import QPen, QColor, QFont, QPixmap
from PyQt6.QtCore import pyqtSignal, QPointF
from core.database import Database

BRUSH_COLOR = QColor(150, 75, 0)
PARCHMENT_COLOR = QColor("#333300")  # темный фон для текста

class MapView(QGraphicsView):
    def __init__(self, db: Database, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db
        self.current_quest_id: Optional[int] = None
        self.mode: str = "brush"
        self.last_pos: Optional[QPointF] = None
        scene = QGraphicsScene(self)
        self.setScene(scene)
        self.setSceneRect(0, 0, 800, 600)
        self.setBackgroundBrush(PARCHMENT_COLOR)

    def scene_obj(self):
        return self.scene()

    def set_quest(self, quest_id: int):
        self.current_quest_id = quest_id

    def set_mode(self, mode: str):
        self.mode = mode

    def mousePressEvent(self, event):
        scene_pos = self.mapToScene(event.position().toPoint())
        self.last_pos = scene_pos
        if self.mode == "brush":
            self._draw_point(scene_pos)
        elif self.mode in {"city", "lair", "tavern"}:
            self._add_marker(scene_pos, self.mode)
        elif self.mode == "text":
            self._add_text(scene_pos)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.mode == "brush" and self.last_pos is not None:
            new_pos = self.mapToScene(event.position().toPoint())
            pen = QPen(BRUSH_COLOR, 3)
            self.scene_obj().addLine(self.last_pos.x(), self.last_pos.y(), new_pos.x(), new_pos.y(), pen)
            self.last_pos = new_pos
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.last_pos = None
        super().mouseReleaseEvent(event)

    def _draw_point(self, pos: QPointF):
        pen = QPen(BRUSH_COLOR, 3)
        self.scene_obj().addEllipse(pos.x(), pos.y(), 1, 1, pen)

    def _add_marker(self, pos: QPointF, kind: str):
        if self.current_quest_id is None:
            return
        color_map = {"city": QColor("green"), "lair": QColor("red"), "tavern": QColor("yellow")}
        color = color_map.get(kind, QColor("white"))
        pen = QPen(color)
        brush = color
        item = self.scene_obj().addEllipse(pos.x() - 5, pos.y() - 5, 10, 10, pen, brush)
        item.setToolTip(kind)
        self.db.add_location(self.current_quest_id, pos.x(), pos.y(), kind, kind)

    def _add_text(self, pos: QPointF):
        text, ok = QInputDialog.getText(self, "Метка", "Текст метки:")
        if not ok or not text:
            return
        font = QFont("Uncial Antiqua", 10)
        item = self.scene_obj().addText(text, font)
        item.setDefaultTextColor(QColor("white"))
        item.setPos(pos)

    def save_image(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Сохранить карту", "", "Images (*.png *.jpg)")
        if not file_path:
            return None
        from PyQt6.QtGui import QImage, QPainter
        image = QImage(800, 600, QImage.Format.Format_ARGB32)
        image.fill(PARCHMENT_COLOR)
        painter = QPainter(image)
        self.render(painter)
        painter.end()
        image.save(file_path)
        return file_path

    def load_background(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Загрузить фон", "", "Images (*.png *.jpg *.jpeg)")
        if not file_path:
            return
        pixmap = QPixmap(file_path)
        self.scene_obj().addPixmap(pixmap)

class MapEditor(QWidget):
    xp_event = pyqtSignal(str)
    def __init__(self, db: Database, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db
        self.view = MapView(db, self)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        toolbar = QToolBar()
        layout.addWidget(toolbar)
        layout.addWidget(self.view)

        # Кнопки слева вертикально
        self.actions = {
            "Кисть": lambda: self.view.set_mode("brush"),
            "Город": lambda: self.view.set_mode("city"),
            "Логово": lambda: self.view.set_mode("lair"),
            "Таверна": lambda: self.view.set_mode("tavern"),
            "Текст": lambda: self.view.set_mode("text"),
            "Сохранить": self._on_save,
            "Фон": self.view.load_background
        }
        for name, func in self.actions.items():
            act = QAction(name, self)
            act.triggered.connect(func)
            toolbar.addAction(act)

    def set_quest(self, quest_id: int):
        self.view.set_quest(quest_id)

    def _on_save(self):
        path = self.view.save_image()
        if path:
            self.xp_event.emit("save_map")
