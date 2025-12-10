from __future__ import annotations
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QFrame
)
from PyQt6.QtGui import QFont, QPalette, QColor
from PyQt6.QtCore import Qt

from core.database import Database
from core.template_engine import TemplateEngine
from core.gamification import XPManager
from gui.quest_wizard import QuestWizard
from gui.map_editor import MapEditor

class MainWindow(QMainWindow):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Quest Master - Гильдия Приключенцев")
        self.resize(1200, 800)

        # Темная тема
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#1e1e1e"))
        palette.setColor(QPalette.ColorRole.WindowText, QColor("white"))
        self.setPalette(palette)

        self.db = Database()
        self.template_engine = TemplateEngine()
        self.xp_manager = XPManager()

        self._build_ui()

    def _build_ui(self) -> None:
        central = QWidget()
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Панель прогресса сверху
        status_panel = QFrame()
        status_panel.setStyleSheet("background: #2b2b2b; border-bottom: 2px solid #3399ff;")
        status_layout = QHBoxLayout(status_panel)
        status_layout.setContentsMargins(10, 5, 10, 5)
        status_layout.setSpacing(20)

        self.level_label = QLabel("Уровень: Ученик")
        self.level_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.level_label.setStyleSheet("color: #3399ff;")

        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                text-align: center; color: white; border: 1px solid #444; border-radius: 5px;
                background: #3a3a3a;
            }
            QProgressBar::chunk {
                background-color: #3399ff; border-radius: 5px;
            }
        """)

        status_layout.addWidget(self.level_label)
        status_layout.addWidget(self.progress_bar)
        status_layout.addStretch()
        main_layout.addWidget(status_panel)

        # Горизонтальные вкладки
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #444; border-radius: 5px; background: #2b2b2b; }
            QTabBar::tab {
                background: #3a3a3a; color: white; min-width: 120px; min-height: 40px;
                margin: 2px; border-radius: 5px; font-weight: bold;
            }
            QTabBar::tab:selected { background: #3399ff; color: white; }
            QTabBar::tab:hover { background: #4da6ff; }
        """)

        self.quest_wizard = QuestWizard(self.db, self.template_engine, self)
        self.quest_wizard.quest_created.connect(self._on_quest_created)
        self.quest_wizard.xp_event.connect(self._on_xp_event)

        self.map_editor = MapEditor(self.db, self)
        self.map_editor.xp_event.connect(self._on_xp_event)

        self.tabs.addTab(self.quest_wizard, "Квесты")
        self.tabs.addTab(self.map_editor, "Редактор карты")

        main_layout.addWidget(self.tabs)
        self.setCentralWidget(central)

        self.map_editor.set_quest(self.quest_wizard.quest_id)

    def _on_quest_created(self, quest_id: int) -> None:
        self.map_editor.set_quest(quest_id)

    def _on_xp_event(self, event: str) -> None:
        self.xp_manager.add_event(event)
        progress = self.xp_manager.get_progress_to_next_level()
        level_name = self.xp_manager.state.get("level_name", "Ученик")
        self.level_label.setText(f"Уровень: {level_name}")
        self.progress_bar.setValue(progress)
