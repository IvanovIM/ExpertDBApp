# group_list_widget.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QScrollArea,
    QMessageBox, QInputDialog, QLabel, QFileDialog
)
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from group_viewer import GroupViewerDialog
from datetime import datetime


class GroupListWidget(QWidget):
    group_selected = pyqtSignal(int, str)  # group_id, group_name

    def __init__(self, db: QSqlDatabase, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        title_label = QLabel("👥 Группы экспертов")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px; 
                font-weight: bold; 
                color: #2c3e50;
                padding: 15px;
                background-color: #3498db;
                color: white;
                border-radius: 10px;
                text-align: center;
            }
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setMinimumHeight(60)
        layout.addWidget(title_label)

        # Область прокрутки для кнопок групп
        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.groups_layout = QVBoxLayout(self.scroll_widget)
        self.groups_layout.setSpacing(12)
        self.groups_layout.setContentsMargins(15, 15, 15, 15)

        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 2px solid #bdc3c7;
                border-radius: 10px;
                background-color: #f8f9fa;
            }
            QScrollArea > QWidget > QWidget {
                background-color: #f8f9fa;
            }
        """)
        layout.addWidget(self.scroll_area)

        # Кнопки управления
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_delete_group = QPushButton("🗑️ Удалить группу")
        self.btn_print = QPushButton("🖨️ Печать")
        self.btn_cancel_delete = QPushButton("✅ Отменить удаление")
        self.btn_cancel_delete.setVisible(False)

        # Стили для кнопок
        delete_button_style = """
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """

        print_button_style = """
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
            QPushButton:pressed {
                background-color: #7d3c98;
            }
        """

        cancel_button_style = """
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """

        self.btn_delete_group.setStyleSheet(delete_button_style)
        self.btn_print.setStyleSheet(print_button_style)
        self.btn_cancel_delete.setStyleSheet(cancel_button_style)

        btn_layout.addWidget(self.btn_delete_group)
        btn_layout.addWidget(self.btn_cancel_delete)
        btn_layout.addWidget(self.btn_print)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Подключаем сигналы
        self.btn_delete_group.clicked.connect(self.activate_delete_mode)
        self.btn_cancel_delete.clicked.connect(self.cancel_delete_mode)
        self.btn_print.clicked.connect(self.print_groups_list)

        # Переменные состояния
        self.delete_mode_active = False
        self.group_buttons = []

    def showEvent(self, event):
        """Переопределяем метод showEvent для автоматической загрузки групп при показе виджета"""
        super().showEvent(event)
        self.load_groups()

    def load_groups(self):
        """Загружает список групп и создает кнопки"""
        # Очищаем layout
        for i in reversed(range(self.groups_layout.count())):
            widget = self.groups_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        query = QSqlQuery(self.db)
        success = query.exec("SELECT id, name, created_at FROM ExpertGroups ORDER BY created_at DESC")

        if not success:
            print(f"Ошибка загрузки групп: {query.lastError().text()}")
            return

        groups_found = False
        self.group_buttons = []

        while query.next():
            groups_found = True
            group_id = query.value(0)
            group_name = query.value(1)
            created_at = query.value(2)

            # Создаем кнопку для группы
            btn = QPushButton()
            btn.setMinimumHeight(80)
            btn.setMaximumHeight(90)

            # Стили для кнопок групп
            normal_style = """
                QPushButton {
                    text-align: left;
                    padding: 15px 20px;
                    border: 2px solid #3498db;
                    border-radius: 10px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ffffff, stop:1 #ecf0f1);
                    color: #2c3e50;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #d6eaf8, stop:1 #aed6f1);
                    border: 2px solid #2980b9;
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3498db, stop:1 #2980b9);
                    color: white;
                }
            """

            delete_style = """
                QPushButton {
                    text-align: left;
                    padding: 15px 20px;
                    border: 2px solid #e74c3c;
                    border-radius: 10px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #fadbd8, stop:1 #f5b7b1);
                    color: #2c3e50;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #f5b7b1, stop:1 #f1948a);
                    border: 2px solid #c0392b;
                }
            """

            btn.setStyleSheet(normal_style)

            # Форматируем текст кнопки
            btn_text = f"📁 {group_name}"
            if created_at:
                date_str = str(created_at)
                if ' ' in date_str:
                    date_part = date_str.split(' ')[0]
                else:
                    date_part = date_str
                btn_text += f"\n📅 Создана: {date_part}"

            btn.setText(btn_text)

            # Обновляем подсказку
            if self.delete_mode_active:
                btn.setToolTip(f"Нажмите для удаления группы: {group_name}")
            else:
                btn.setToolTip(f"Нажмите для просмотра группы: {group_name}")

            btn.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            btn.setProperty("group_id", group_id)
            btn.setProperty("group_name", group_name)

            btn.clicked.connect(lambda checked, gid=group_id, gname=group_name:
                                self.on_group_clicked(gid, gname))

            self.groups_layout.addWidget(btn)
            self.group_buttons.append(btn)

        # Если групп нет, показываем сообщение
        if not groups_found:
            no_groups_label = QLabel("🎯 Группы не найдены\nСоздайте первую группу через фильтр экспертов")
            no_groups_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_groups_label.setStyleSheet("""
                QLabel {
                    color: #7f8c8d;
                    font-size: 16px;
                    padding: 60px;
                    background-color: #f8f9fa;
                    border-radius: 10px;
                    border: 2px dashed #bdc3c7;
                }
            """)
            self.groups_layout.addWidget(no_groups_label)

        self.groups_layout.addStretch()
        self.update_group_buttons_style()

        # Принудительно обновляем отображение
        self.scroll_widget.update()
        self.scroll_area.update()

    def print_groups_list(self):
        """Сохраняет список групп в файл для печати"""
        try:
            # Получаем список всех групп
            query = QSqlQuery(self.db)
            query.exec("SELECT id, name, created_at FROM ExpertGroups ORDER BY name")

            groups_data = []
            while query.next():
                group_id = query.value(0)
                group_name = query.value(1)
                created_at = query.value(2)

                # Получаем количество экспертов в группе
                count_query = QSqlQuery(self.db)
                count_query.prepare("SELECT COUNT(*) FROM GroupExperts WHERE group_id = ?")
                count_query.addBindValue(group_id)
                count_query.exec()
                expert_count = 0
                if count_query.next():
                    expert_count = count_query.value(0)

                groups_data.append({
                    'id': group_id,
                    'name': group_name,
                    'created_at': created_at,
                    'expert_count': expert_count
                })

            if not groups_data:
                QMessageBox.information(self, "Печать", "Нет групп для печати")
                return

            # Диалог выбора файла
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить список групп для печати",
                f"список_групп_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                "Текстовые файлы (*.txt);;Все файлы (*)"
            )

            if not file_path:
                return

            # Создаем содержимое файла
            content = "СПИСОК ГРУПП ЭКСПЕРТОВ\n"
            content += "=" * 50 + "\n"
            content += f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
            content += f"Всего групп: {len(groups_data)}\n"
            content += "=" * 50 + "\n\n"

            for i, group in enumerate(groups_data, 1):
                content += f"{i}. {group['name']}\n"
                content += f"   ID группы: {group['id']}\n"
                content += f"   Дата создания: {group['created_at']}\n"
                content += f"   Количество экспертов: {group['expert_count']}\n"
                content += "-" * 40 + "\n"

            # Сохраняем файл
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            QMessageBox.information(
                self,
                "Печать",
                f"Список групп сохранен в файл:\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении файла: {str(e)}")

    def activate_delete_mode(self):
        """Активирует режим удаления групп"""
        self.delete_mode_active = True
        self.btn_delete_group.setVisible(False)
        self.btn_cancel_delete.setVisible(True)

        # Обновляем стили кнопок групп
        self.update_group_buttons_style()

        QMessageBox.information(
            self,
            "🔴 Режим удаления",
            "Режим удаления активирован. Нажмите на группу, которую хотите удалить.\n"
            "Для отмены нажмите кнопку '✅ Отменить удаление'."
        )

    def cancel_delete_mode(self):
        """Отменяет режим удаления"""
        self.delete_mode_active = False
        self.btn_delete_group.setVisible(True)
        self.btn_cancel_delete.setVisible(False)

        # Обновляем стили кнопок групп
        self.update_group_buttons_style()

        QMessageBox.information(
            self,
            "🟢 Режим удаления отменен",
            "Режим удаления отменен. Теперь вы можете просматривать группы."
        )

    def update_group_buttons_style(self):
        """Обновляет стили кнопок групп в зависимости от режима"""
        if self.delete_mode_active:
            style = """
                QPushButton {
                    text-align: left;
                    padding: 15px 20px;
                    border: 2px solid #e74c3c;
                    border-radius: 10px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #fadbd8, stop:1 #f5b7b1);
                    color: #2c3e50;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #f5b7b1, stop:1 #f1948a);
                    border: 2px solid #c0392b;
                }
            """
            for btn in self.group_buttons:
                btn.setStyleSheet(style)
                group_name = btn.property("group_name")
                btn.setToolTip(f"Нажмите для удаления группы: {group_name}")
        else:
            style = """
                QPushButton {
                    text-align: left;
                    padding: 15px 20px;
                    border: 2px solid #3498db;
                    border-radius: 10px;
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ffffff, stop:1 #ecf0f1);
                    color: #2c3e50;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #d6eaf8, stop:1 #aed6f1);
                    border: 2px solid #2980b9;
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3498db, stop:1 #2980b9);
                    color: white;
                }
            """
            for btn in self.group_buttons:
                btn.setStyleSheet(style)
                group_name = btn.property("group_name")
                btn.setToolTip(f"Нажмите для просмотра группы: {group_name}")

    def on_group_clicked(self, group_id, group_name):
        """Обработчик клика по кнопке группы"""
        if self.delete_mode_active:
            # Режим удаления - показываем подтверждение удаления
            self.show_delete_confirmation(group_id, group_name)
        else:
            # Обычный режим - показываем группу
            self.group_selected.emit(group_id, group_name)

    def show_delete_confirmation(self, group_id, group_name):
        """Показывает диалог подтверждения удаления"""
        # Создаем кастомный MessageBox с русскими кнопками
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("🗑️ Удаление группы")
        msg_box.setText(f"Вы действительно хотите удалить группу '{group_name}'?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        # Создаем кастомные кнопки
        btn_delete = msg_box.addButton("🗑️ Удалить", QMessageBox.ButtonRole.YesRole)
        btn_cancel = msg_box.addButton("❌ Отменить", QMessageBox.ButtonRole.NoRole)

        # Устанавливаем кнопку по умолчанию
        msg_box.setDefaultButton(btn_cancel)

        # Показываем диалог
        msg_box.exec()

        # Проверяем какая кнопка была нажата
        if msg_box.clickedButton() == btn_delete:
            self.delete_group(group_id, group_name)
        else:
            # Отмена удаления - остаемся в режиме удаления
            pass

    def delete_group(self, group_id, group_name):
        """Удаляет группу из базы данных"""
        try:
            query = QSqlQuery(self.db)

            # Сначала удаляем связи экспертов с группой
            query.prepare("DELETE FROM GroupExperts WHERE group_id = ?")
            query.addBindValue(group_id)
            if not query.exec():
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления экспертов группы: {query.lastError().text()}")
                return

            # Затем удаляем саму группу
            query.prepare("DELETE FROM ExpertGroups WHERE id = ?")
            query.addBindValue(group_id)

            if query.exec():
                QMessageBox.information(self, "✅ Успех", f"Группа '{group_name}' удалена успешно")

                # Выходим из режима удаления
                self.cancel_delete_mode()

                # Перезагружаем список групп
                self.load_groups()
            else:
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка удаления группы: {query.lastError().text()}")

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка при удалении группы: {str(e)}")