from __future__ import annotations
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QSpinBox, QTextEdit, QPushButton, QDateTimeEdit, QMessageBox
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import pyqtSignal, Qt
from core.database import Database
from core.template_engine import TemplateEngine
from datetime import datetime

class QuestWizard(QWidget):
    quest_created = pyqtSignal(int)
    xp_event = pyqtSignal(str)

    def __init__(self, db: Database, template_engine: TemplateEngine, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db
        self.template_engine = template_engine
        self.quest_id = 0

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Название квеста
        self.title_edit = QLineEdit()
        self.title_edit.setMaxLength(50)
        layout.addWidget(QLabel("Название квеста:"))
        layout.addWidget(self.title_edit)

        # Сложность и награда горизонтально
        h_layout = QHBoxLayout()
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["Легкий", "Средний", "Сложный", "Эпический"])
        self.reward_spin = QSpinBox()
        self.reward_spin.setRange(10, 10000)
        h_layout.addWidget(QLabel("Сложность:"))
        h_layout.addWidget(self.difficulty_combo)
        h_layout.addWidget(QLabel("Награда:"))
        h_layout.addWidget(self.reward_spin)
        layout.addLayout(h_layout)

        # Описание с уменьшенным размером
        layout.addWidget(QLabel("Описание:"))
        self.description_edit = QTextEdit()
        self.description_edit.setFixedHeight(120)
        layout.addWidget(self.description_edit)

        # Дедлайн
        self.deadline_edit = QDateTimeEdit(datetime.now())
        self.deadline_edit.setDisplayFormat("yyyy-MM-dd HH:mm")
        layout.addWidget(QLabel("Дедлайн:"))
        layout.addWidget(self.deadline_edit)

        # Кнопки справа
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.create_btn = QPushButton("Создать квест")
        self.create_btn.clicked.connect(self._create_quest)
        self.export_btn = QPushButton("Экспорт PDF/DOCX")
        self.export_btn.clicked.connect(self._export_quest)
        btn_layout.addWidget(self.create_btn)
        btn_layout.addWidget(self.export_btn)
        layout.addLayout(btn_layout)

    def _create_quest(self):
        title = self.title_edit.text().strip()
        description = self.description_edit.toPlainText().strip()
        if not title or not description:
            QMessageBox.warning(self, "Ошибка", "Название и описание обязательны!")
            return
        quest = {
            "title": title,
            "difficulty": self.difficulty_combo.currentText(),
            "reward": self.reward_spin.value(),
            "description": description,
            "deadline": self.deadline_edit.dateTime().toString(Qt.DateFormat.ISODate),
        }
        self.quest_id = self.db.add_quest(quest)
        self.quest_created.emit(self.quest_id)
        self.xp_event.emit("create_quest")
        QMessageBox.information(self, "Готово", f"Квест '{title}' создан!")
        self._clear_fields()

    def _export_quest(self):
        if self.quest_id == 0:
            QMessageBox.warning(self, "Ошибка", "Сначала создайте квест!")
            return
        quest = self.db.get_quest(self.quest_id)
        self.template_engine.export_from_template(quest, "guild_contract.html", as_pdf=True)
        self.template_engine.export_from_template(quest, "guild_contract.html", as_pdf=False)
        self.xp_event.emit("export_quest")
        QMessageBox.information(self, "Готово", "Квест экспортирован в PDF и DOCX!")

    def _clear_fields(self):
        self.title_edit.clear()
        self.description_edit.clear()
        self.reward_spin.setValue(10)
        self.difficulty_combo.setCurrentIndex(0)
