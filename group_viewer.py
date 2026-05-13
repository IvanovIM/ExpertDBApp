# group_viewer.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QPushButton, QMessageBox, QGroupBox, QListWidgetItem, QFileDialog, QInputDialog
)
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtCore import Qt
from datetime import datetime


class GroupViewerDialog(QDialog):
    def __init__(self, db: QSqlDatabase, group_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("👥 Просмотр группы")
        self.db = db
        self.group_id = group_id
        self.resize(450, 450)
        self.setModal(True)

        # Стиль для диалога
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 11px;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 5px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 5px;
                padding: 0 3px 0 3px;
                background-color: #3498db;
                color: white;
                border-radius: 2px;
                font-size: 9px;
            }
            QLabel {
                color: #2c3e50;
                font-weight: bold;
                font-size: 9px;
            }
            QLineEdit, QListWidget {
                padding: 4px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background-color: white;
                font-size: 9px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 4px 8px;
                border-radius: 3px;
                font-weight: bold;
                font-size: 9px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)

        # Информация о группе
        info_group = QGroupBox("📋 Информация о группе")
        info_layout = QHBoxLayout(info_group)
        info_layout.setSpacing(5)
        info_layout.setContentsMargins(6, 8, 6, 6)
        info_layout.addWidget(QLabel("Название:"))
        self.group_name_edit = QLineEdit()
        self.group_name_edit.setPlaceholderText("название группы...")
        self.group_name_edit.setFixedHeight(22)
        info_layout.addWidget(self.group_name_edit)

        # Кнопка "Сохранить как"
        self.btn_save_as = QPushButton("💾 Сохранить как")
        self.btn_save_as.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        self.btn_save_as.setFixedHeight(22)
        info_layout.addWidget(self.btn_save_as)

        self.btn_save_name = QPushButton("💾 Сохранить")
        self.btn_save_name.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.btn_save_name.setFixedHeight(22)
        info_layout.addWidget(self.btn_save_name)
        layout.addWidget(info_group)

        # Управление экспертами
        management_group = QGroupBox("👨‍🎓 Управление экспертами")
        management_layout = QVBoxLayout(management_group)
        management_layout.setSpacing(4)
        management_layout.setContentsMargins(6, 8, 6, 6)

        # Две колонки: доступные эксперты и эксперты в группе
        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(8)

        # Доступные эксперты
        available_group = QGroupBox("📥 Доступные")
        available_layout = QVBoxLayout(available_group)
        available_layout.setSpacing(4)
        available_layout.setContentsMargins(4, 6, 4, 4)
        self.available_experts_list = QListWidget()
        self.available_experts_list.setFixedHeight(180)
        available_layout.addWidget(self.available_experts_list)
        self.btn_add_expert = QPushButton("➡️ Добавить")
        self.btn_add_expert.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.btn_add_expert.setFixedHeight(22)
        available_layout.addWidget(self.btn_add_expert)
        columns_layout.addWidget(available_group)

        # Эксперты в группе
        group_experts_group = QGroupBox("📤 В группе")
        group_experts_layout = QVBoxLayout(group_experts_group)
        group_experts_layout.setSpacing(4)
        group_experts_layout.setContentsMargins(4, 6, 4, 4)
        self.group_experts_list = QListWidget()
        self.group_experts_list.setFixedHeight(180)
        group_experts_layout.addWidget(self.group_experts_list)
        self.btn_remove_expert = QPushButton("⬅️ Удалить")
        self.btn_remove_expert.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.btn_remove_expert.setFixedHeight(22)
        group_experts_layout.addWidget(self.btn_remove_expert)
        columns_layout.addWidget(group_experts_group)

        management_layout.addLayout(columns_layout)
        layout.addWidget(management_group)

        # Кнопки закрытия и печати
        btn_layout = QHBoxLayout()
        self.btn_print = QPushButton("🖨️ Печать")
        self.btn_print.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        self.btn_print.setFixedHeight(25)

        self.btn_close = QPushButton("❌ Закрыть")
        self.btn_close.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.btn_close.setFixedHeight(25)

        btn_layout.addWidget(self.btn_print)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_close)
        layout.addLayout(btn_layout)

        # Подключаем сигналы
        self.btn_save_name.clicked.connect(self.save_group_name)
        self.btn_save_as.clicked.connect(self.save_group_as)
        self.btn_add_expert.clicked.connect(self.add_expert_to_group)
        self.btn_remove_expert.clicked.connect(self.remove_expert_from_group)
        self.btn_close.clicked.connect(self.accept)
        self.btn_print.clicked.connect(self.print_group)

        # Загружаем данные
        self.load_group_data()
        self.load_available_experts()
        self.load_group_experts()

    def load_group_data(self):
        """Загружает информацию о группе"""
        query = QSqlQuery(self.db)
        query.prepare("SELECT name, created_at FROM ExpertGroups WHERE id = ?")
        query.addBindValue(self.group_id)

        if query.exec() and query.next():
            group_name = query.value(0)
            created_at = query.value(1)
            self.group_name_edit.setText(group_name)
            self.setWindowTitle(f"👥 Группа: {group_name}")

    def load_available_experts(self):
        """Загружает экспертов, которых можно добавить в группу"""
        self.available_experts_list.clear()

        query = QSqlQuery(self.db)
        query.prepare("""
            SELECT kod, name, region, city 
            FROM Experts 
            WHERE kod NOT IN (
                SELECT expert_kod FROM GroupExperts WHERE group_id = ?
            )
            ORDER BY name
        """)
        query.addBindValue(self.group_id)

        if query.exec():
            while query.next():
                expert_id = query.value(0)
                expert_name = query.value(1)
                expert_region = query.value(2)
                expert_city = query.value(3)

                item_text = f"{expert_name} (ID: {expert_id})"
                if expert_region:
                    item_text += f" | {expert_region}"
                if expert_city:
                    item_text += f", {expert_city}"

                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, expert_id)
                self.available_experts_list.addItem(item)

    def load_group_experts(self):
        """Загружает экспертов, которые уже в группе"""
        self.group_experts_list.clear()

        query = QSqlQuery(self.db)
        query.prepare("""
            SELECT e.kod, e.name, e.region, e.city 
            FROM Experts e
            JOIN GroupExperts ge ON e.kod = ge.expert_kod
            WHERE ge.group_id = ?
            ORDER BY e.name
        """)
        query.addBindValue(self.group_id)

        if query.exec():
            while query.next():
                expert_id = query.value(0)
                expert_name = query.value(1)
                expert_region = query.value(2)
                expert_city = query.value(3)

                item_text = f"{expert_name} (ID: {expert_id})"
                if expert_region:
                    item_text += f" | {expert_region}"
                if expert_city:
                    item_text += f", {expert_city}"

                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, expert_id)
                self.group_experts_list.addItem(item)

    def save_group_name(self):
        """Сохраняет новое название группы"""
        new_name = self.group_name_edit.text().strip()
        if not new_name:
            QMessageBox.warning(self, "❌ Ошибка", "Введите название группы")
            return

        query = QSqlQuery(self.db)
        query.prepare("UPDATE ExpertGroups SET name = ? WHERE id = ?")
        query.addBindValue(new_name)
        query.addBindValue(self.group_id)

        if query.exec():
            QMessageBox.information(self, "✅ Успех", "Название группы сохранено")
            self.setWindowTitle(f"👥 Группа: {new_name}")
        else:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка сохранения: {query.lastError().text()}")

    def save_group_as(self):
        """Сохраняет группу под новым названием"""
        new_name, ok = QInputDialog.getText(
            self,
            "Сохранить группу как",
            "Введите новое название группы:",
            text=self.group_name_edit.text().strip()
        )

        if not ok or not new_name.strip():
            return

        try:
            # Создаем новую группу
            query = QSqlQuery(self.db)
            query.prepare("INSERT INTO ExpertGroups (name, created_at) VALUES (?, datetime('now'))")
            query.addBindValue(new_name.strip())

            if not query.exec():
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка создания группы: {query.lastError().text()}")
                return

            new_group_id = query.lastInsertId()

            # Копируем всех экспертов из текущей группы в новую
            copy_query = QSqlQuery(self.db)
            copy_query.prepare("""
                INSERT INTO GroupExperts (group_id, expert_kod)
                SELECT ?, expert_kod FROM GroupExperts WHERE group_id = ?
            """)
            copy_query.addBindValue(new_group_id)
            copy_query.addBindValue(self.group_id)

            if copy_query.exec():
                QMessageBox.information(
                    self,
                    "✅ Успех",
                    f"Группа сохранена под названием '{new_name}'\n"
                    f"Скопировано экспертов: {copy_query.numRowsAffected()}"
                )
                # Обновляем текущее название
                self.group_name_edit.setText(new_name.strip())
                self.group_id = new_group_id
                self.setWindowTitle(f"👥 Группа: {new_name}")
            else:
                # Если не удалось скопировать экспертов, удаляем созданную группу
                delete_query = QSqlQuery(self.db)
                delete_query.prepare("DELETE FROM ExpertGroups WHERE id = ?")
                delete_query.addBindValue(new_group_id)
                delete_query.exec()

                QMessageBox.critical(
                    self,
                    "❌ Ошибка",
                    f"Ошибка копирования экспертов: {copy_query.lastError().text()}"
                )

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка при сохранении группы: {str(e)}")

    def add_expert_to_group(self):
        """Добавляет выбранного эксперта в группу"""
        selected_items = self.available_experts_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "❌ Ошибка", "Выберите эксперта для добавления")
            return

        for item in selected_items:
            expert_id = item.data(Qt.ItemDataRole.UserRole)

            query = QSqlQuery(self.db)
            query.prepare("INSERT INTO GroupExperts (group_id, expert_kod) VALUES (?, ?)")
            query.addBindValue(self.group_id)
            query.addBindValue(expert_id)

            if not query.exec():
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка добавления эксперта: {query.lastError().text()}")
                return

        QMessageBox.information(self, "✅ Успех", f"Добавлено экспертов: {len(selected_items)}")
        self.load_available_experts()
        self.load_group_experts()

    def remove_expert_from_group(self):
        """Удаляет выбранного эксперта из группы"""
        selected_items = self.group_experts_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "❌ Ошибка", "Выберите эксперта для удаления")
            return

        for item in selected_items:
            expert_id = item.data(Qt.ItemDataRole.UserRole)

            query = QSqlQuery(self.db)
            query.prepare("DELETE FROM GroupExperts WHERE group_id = ? AND expert_kod = ?")
            query.addBindValue(self.group_id)
            query.addBindValue(expert_id)

            if not query.exec():
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка удаления эксперта: {query.lastError().text()}")
                return

        QMessageBox.information(self, "✅ Успех", f"Удалено экспертов: {len(selected_items)}")
        self.load_available_experts()
        self.load_group_experts()

    def print_group(self):
        """Сохраняет информацию о группе в файл для печати"""
        try:
            # Получаем информацию о группе
            query = QSqlQuery(self.db)
            query.prepare("SELECT name, created_at FROM ExpertGroups WHERE id = ?")
            query.addBindValue(self.group_id)

            if not query.exec() or not query.next():
                QMessageBox.critical(self, "Ошибка", "Не удалось получить информацию о группе")
                return

            group_name = query.value(0)
            created_at = query.value(1)

            # Получаем список экспертов в группе
            experts_query = QSqlQuery(self.db)
            experts_query.prepare("""
                SELECT e.kod, e.name, e.region, e.city, e.grnti, e.key_words
                FROM Experts e
                JOIN GroupExperts ge ON e.kod = ge.expert_kod
                WHERE ge.group_id = ?
                ORDER BY e.name
            """)
            experts_query.addBindValue(self.group_id)

            experts_data = []
            if experts_query.exec():
                while experts_query.next():
                    experts_data.append({
                        'kod': experts_query.value(0),
                        'name': experts_query.value(1),
                        'region': experts_query.value(2),
                        'city': experts_query.value(3),
                        'grnti': experts_query.value(4),
                        'key_words': experts_query.value(5)
                    })

            # Диалог выбора файла
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить информацию о группе для печати",
                f"группа_{group_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                "Текстовые файлы (*.txt);;Все файлы (*)"
            )

            if not file_path:
                return

            # Создаем содержимое файла
            content = f"ГРУППА ЭКСПЕРТОВ: {group_name}\n"
            content += "=" * 60 + "\n"
            content += f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
            content += f"Дата создания группы: {created_at}\n"
            content += f"Количество экспертов в группе: {len(experts_data)}\n"
            content += "=" * 60 + "\n\n"

            content += "СПИСОК ЭКСПЕРТОВ:\n"
            content += "-" * 60 + "\n"

            for i, expert in enumerate(experts_data, 1):
                content += f"\n{i}. {expert['name']}\n"
                content += f"   Код: {expert['kod']}\n"
                if expert['region']:
                    content += f"   Регион: {expert['region']}\n"
                if expert['city']:
                    content += f"   Город: {expert['city']}\n"
                if expert['grnti']:
                    content += f"   ГРНТИ: {expert['grnti']}\n"
                if expert['key_words']:
                    content += f"   Ключевые слова: {expert['key_words']}\n"
                content += "-" * 40 + "\n"

            # Сохраняем файл
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            QMessageBox.information(
                self,
                "Печать",
                f"Информация о группе сохранена в файл:\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении файла: {str(e)}")