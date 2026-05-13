# expert_card.py
from datetime import datetime
import re

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGroupBox, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView,
    QFileDialog
)
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtCore import Qt


class ExpertCardDialog(QDialog):
    def __init__(self, db: QSqlDatabase, expert_kod, parent=None):
        super().__init__(parent)
        self.db = db
        self.expert_kod = expert_kod
        self.data = {}

        self.setWindowTitle("🪪 Карточка эксперта")
        self.resize(700, 420)
        self.setModal(True)

        self.setStyleSheet("""
            QDialog { background-color: #f8f9fa; }
            QGroupBox {
                font-weight: bold; font-size: 11px; color: #2c3e50;
                border: 1px solid #bdc3c7; border-radius: 5px;
                margin-top: 5px; padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin; left: 5px;
                padding: 0 3px 0 3px;
                background-color: #3498db; color: white;
                border-radius: 2px; font-size: 9px;
            }
            QLabel { color: #2c3e50; font-weight: bold; font-size: 10px; }
            QTableWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 6px;
                border: none;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(10, 10, 10, 10)

        self.title_label = QLabel("")
        layout.addWidget(self.title_label)

        group = QGroupBox("📋 Данные эксперта")
        g_layout = QVBoxLayout(group)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Поле", "Значение"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(self.table.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(self.table.SelectionBehavior.SelectRows)
        self.table.setWordWrap(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        g_layout.addWidget(self.table)
        layout.addWidget(group)

        # Кнопки
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_print = QPushButton("🖨 Печать")
        self.btn_print.setStyleSheet("""
            QPushButton { background-color: #3498db; color: white; border-radius: 4px; padding: 6px 10px; }
            QPushButton:hover { background-color: #2980b9; }
        """)
        self.btn_print.clicked.connect(self.save_to_txt)
        btn_layout.addWidget(self.btn_print)

        btn_close = QPushButton("❌ Закрыть")
        btn_close.setStyleSheet("""
            QPushButton { background-color: #95a5a6; color: white; border-radius: 4px; padding: 6px 10px; }
            QPushButton:hover { background-color: #7f8c8d; }
        """)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)

        layout.addLayout(btn_layout)

        self.load_expert()

    def _safe_str(self, v) -> str:
        return "" if v is None else str(v)

    def _safe_filename(self, s: str) -> str:
        """Делает строку безопасной для имени файла (убирает запрещённые символы)."""
        if s is None:
            return ""
        s = str(s).strip()
        # Запрещённые в Windows символы: <>:"/\\|?* и управляющие
        s = re.sub(r'[<>:"/\\|?*]', "_", s)
        s = re.sub(r"\s+", " ", s)
        s = s.replace(" ", "_")
        return s[:120]  # ограничим длину

    def load_expert(self):
        query = QSqlQuery(self.db)
        query.prepare("""
            SELECT kod, name, region, city, grnti, key_words, take_part, input_date
            FROM Experts
            WHERE kod = ?
        """)
        query.addBindValue(self.expert_kod)

        if (not query.exec()) or (not query.next()):
            QMessageBox.critical(self, "❌ Ошибка", "Не удалось загрузить данные эксперта")
            self.reject()
            return

        self.data = {
            "Код": self._safe_str(query.value(0)),
            "ФИО": self._safe_str(query.value(1)),
            "Регион": self._safe_str(query.value(2)),
            "Город": self._safe_str(query.value(3)),
            "ГРНТИ": self._safe_str(query.value(4)),
            "Ключевые слова": self._safe_str(query.value(5)),
            "Участие": self._safe_str(query.value(6)),
            "Дата ввода": self._safe_str(query.value(7)),
        }

        self.title_label.setText(f"👨‍🎓 {self.data.get('ФИО', '')}  |  ID: {self.data.get('Код', '')}")

        self.table.setRowCount(len(self.data))
        for row, (field, value) in enumerate(self.data.items()):
            item_field = QTableWidgetItem(field)
            item_value = QTableWidgetItem(value)

            item_field.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            item_value.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)

            self.table.setItem(row, 0, item_field)
            self.table.setItem(row, 1, item_value)

        self.table.resizeRowsToContents()

    def save_to_txt(self):
        """Сохраняет карточку эксперта в TXT (по кнопке 'Печать')."""
        if not self.data:
            QMessageBox.warning(self, "⚠️ Нет данных", "Сначала загрузите данные эксперта.")
            return

        code = self.data.get('Код', self.expert_kod)
        fio = self._safe_filename(self.data.get('ФИО', ''))
        # Если ФИО пустое — оставляем только код
        if fio:
            default_name = f"expert_{code}_{fio}.txt"
        else:
            default_name = f"expert_{code}.txt"
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить карточку эксперта",
            default_name,
            "Text files (*.txt);;All files (*)"
        )
        if not path:
            return

        # Формируем текст
        lines = []
        lines.append("Карточка эксперта")
        lines.append(f"Дата выгрузки: {datetime.now():%Y-%m-%d %H:%M}")
        lines.append("-" * 40)
        for k, v in self.data.items():
            lines.append(f"{k}: {v}")
        lines.append("-" * 40)

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            QMessageBox.information(self, "✅ Готово", f"Файл сохранён:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Не удалось сохранить файл:\n{e}")
