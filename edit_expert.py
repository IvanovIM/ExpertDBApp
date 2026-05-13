# edit_expert.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QComboBox, QMessageBox, QGroupBox
)
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIntValidator
import re


class EditExpertDialog(QDialog):
    def __init__(self, db: QSqlDatabase, expert_kod, parent=None):
        super().__init__(parent)
        self.db = db
        self.expert_kod = expert_kod
        self.setWindowTitle("✏️ Редактирование эксперта")
        self.resize(500, 500)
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
                background-color: #f39c12;
                color: white;
                border-radius: 2px;
                font-size: 9px;
            }
            QLabel {
                color: #2c3e50;
                font-weight: bold;
                min-width: 80px;
                font-size: 9px;
            }
            QLineEdit, QComboBox, QTextEdit {
                padding: 4px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background-color: white;
                font-size: 9px;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border-color: #3498db;
            }
            QLineEdit::placeholder {
                color: #95a5a6;
                font-style: italic;
                font-size: 8px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)

        # --- ФИО ---
        name_group = QGroupBox("👨‍🎓 ФИО эксперта")
        name_layout = QHBoxLayout(name_group)
        name_layout.setSpacing(5)
        name_layout.setContentsMargins(6, 8, 6, 6)
        name_layout.addWidget(QLabel("ФИО:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Введите ФИО...")
        self.name_edit.setFixedHeight(22)
        name_layout.addWidget(self.name_edit)
        layout.addWidget(name_group)

        # --- Регион и город ---
        location_group = QGroupBox("🌍 Местоположение")
        location_layout = QVBoxLayout(location_group)
        location_layout.setSpacing(3)
        location_layout.setContentsMargins(6, 8, 6, 6)

        # Регион
        region_layout = QHBoxLayout()
        region_layout.setSpacing(5)
        region_layout.addWidget(QLabel("Регион:"))
        self.region_combo = QComboBox()
        self.region_combo.setEditable(True)
        self.region_combo.setFixedHeight(22)
        self.region_combo.currentTextChanged.connect(self.update_cities)
        region_layout.addWidget(self.region_combo)
        location_layout.addLayout(region_layout)

        # Город
        city_layout = QHBoxLayout()
        city_layout.setSpacing(5)
        city_layout.addWidget(QLabel("Город:"))
        self.city_combo = QComboBox()
        self.city_combo.setEditable(True)
        self.city_combo.setFixedHeight(22)
        city_layout.addWidget(self.city_combo)
        location_layout.addLayout(city_layout)

        layout.addWidget(location_group)

        # --- ГРНТИ ---
        grnti_group = QGroupBox("📚 Рубрики ГРНТИ")
        grnti_layout = QVBoxLayout(grnti_group)
        grnti_layout.setSpacing(3)
        grnti_layout.setContentsMargins(6, 8, 6, 6)

        # Основные рубрики
        main_grnti_layout = QHBoxLayout()
        main_grnti_layout.setSpacing(5)
        main_grnti_layout.addWidget(QLabel("Основной:"))
        self.grnti_main_combo = QComboBox()
        self.grnti_main_combo.setFixedHeight(22)
        self.grnti_main_combo.currentIndexChanged.connect(self.on_main_grnti_changed)
        main_grnti_layout.addWidget(self.grnti_main_combo)
        grnti_layout.addLayout(main_grnti_layout)

        # Дополнительные коды
        extra_grnti_layout = QHBoxLayout()
        extra_grnti_layout.setSpacing(5)
        extra_grnti_layout.addWidget(QLabel("Дополнительный:"))
        self.grnti_extra_combo = QComboBox()
        self.grnti_extra_combo.setFixedHeight(22)
        self.grnti_extra_combo.currentIndexChanged.connect(self.on_extra_grnti_changed)
        extra_grnti_layout.addWidget(self.grnti_extra_combo)
        grnti_layout.addLayout(extra_grnti_layout)

        # Строка ввода ГРНТИ
        input_grnti_layout = QHBoxLayout()
        input_grnti_layout.setSpacing(5)
        input_grnti_layout.addWidget(QLabel("Выбранный код:"))
        self.grnti_input_edit = QLineEdit()
        self.grnti_input_edit.setFixedHeight(22)
        self.grnti_input_edit.setText("[  .  .  ]")
        # Валидатор - разрешаем только цифры
        validator = QIntValidator(0, 99, self)
        self.grnti_input_edit.setValidator(validator)
        self.grnti_input_edit.textChanged.connect(self.on_grnti_input_changed)
        input_grnti_layout.addWidget(self.grnti_input_edit)
        grnti_layout.addLayout(input_grnti_layout)

        # Кнопки ГРНТИ
        btn_grnti_layout = QHBoxLayout()
        btn_grnti_layout.setSpacing(3)
        self.btn_erase_number = QPushButton("🔙 Стереть число")
        self.btn_next_code = QPushButton("⏭️ Следующий код")
        self.btn_clear_grnti = QPushButton("🗑️ Очистить")

        grnti_button_style = """
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 3px 6px;
                border-radius: 2px;
                font-size: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """

        self.btn_erase_number.setStyleSheet(grnti_button_style)
        self.btn_next_code.setStyleSheet(grnti_button_style)
        self.btn_clear_grnti.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 3px 6px;
                border-radius: 2px;
                font-size: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)

        self.btn_erase_number.setFixedHeight(20)
        self.btn_next_code.setFixedHeight(20)
        self.btn_clear_grnti.setFixedHeight(20)

        btn_grnti_layout.addWidget(self.btn_erase_number)
        btn_grnti_layout.addWidget(self.btn_next_code)
        btn_grnti_layout.addWidget(self.btn_clear_grnti)
        grnti_layout.addLayout(btn_grnti_layout)

        layout.addWidget(grnti_group)

        # --- Ключевые слова ---
        keywords_group = QGroupBox("🔤 Ключевые слова")
        keywords_layout = QHBoxLayout(keywords_group)
        keywords_layout.setSpacing(5)
        keywords_layout.setContentsMargins(6, 8, 6, 6)
        keywords_layout.addWidget(QLabel("Слова:"))
        self.key_words_edit = QLineEdit()
        self.key_words_edit.setPlaceholderText("через запятую...")
        self.key_words_edit.setFixedHeight(22)
        keywords_layout.addWidget(self.key_words_edit)
        layout.addWidget(keywords_group)

        # --- Кнопки ---
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)
        self.btn_save = QPushButton("💾 Сохранить")
        self.btn_cancel = QPushButton("❌ Отменить")

        save_style = """
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 5px 10px;
                font-weight: bold;
                border-radius: 3px;
                font-size: 9px;
                border: none;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """

        cancel_style = """
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 5px 10px;
                font-weight: bold;
                border-radius: 3px;
                font-size: 9px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """

        self.btn_save.setStyleSheet(save_style)
        self.btn_cancel.setStyleSheet(cancel_style)

        self.btn_save.setFixedHeight(25)
        self.btn_cancel.setFixedHeight(25)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

        self.btn_save.clicked.connect(self.save_expert)
        self.btn_cancel.clicked.connect(self.cancel)
        self.btn_erase_number.clicked.connect(self.erase_number)
        self.btn_next_code.clicked.connect(self.next_code)
        self.btn_clear_grnti.clicked.connect(self.clear_grnti_codes)

        # Переменные для управления ГРНТИ
        self.current_grnti_text = "[  .  .  ]"
        self.cursor_position = 0

        self.load_initial_data()

    def load_initial_data(self):
        if not self.load_expert_data():
            self.reject()
            return

        self.load_regions()
        self.load_grnti_data()

    def load_expert_data(self):
        try:
            query = QSqlQuery(self.db)
            query.prepare("SELECT * FROM Experts WHERE kod = ?")
            query.addBindValue(self.expert_kod)

            if not query.exec():
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка загрузки: {query.lastError().text()}")
                return False

            if query.next():
                self.expert_data = {
                    'kod': query.value(0),
                    'name': query.value(1),
                    'region': query.value(2),
                    'city': query.value(3),
                    'grnti': query.value(4),
                    'key_words': query.value(5),
                    'take_part': query.value(6),
                    'input_date': query.value(7)
                }

                self.name_edit.setText(str(self.expert_data['name']) if self.expert_data['name'] else "")
                self.key_words_edit.setText(str(self.expert_data['key_words']) if self.expert_data['key_words'] else "")

                # Загружаем ГРНТИ коды в новый формат
                if self.expert_data['grnti']:
                    grnti_text = str(self.expert_data['grnti'])
                    self.convert_grnti_to_display(grnti_text)

                return True
            else:
                QMessageBox.critical(self, "❌ Ошибка", f"Эксперт с кодом {self.expert_kod} не найден")
                return False

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Исключение: {str(e)}")
            return False

    def convert_grnti_to_display(self, grnti_text):
        """Конвертирует ГРНТИ из формата БД в отображаемый формат"""
        if not grnti_text:
            self.grnti_input_edit.setText("[  .  .  ]")
            return

        # Разделяем на отдельные коды
        codes = grnti_text.split(';')
        display_codes = []

        for code in codes:
            code = code.strip()
            if not code:
                continue

            # Разделяем на части
            parts = code.split('.')
            display_parts = []

            for i, part in enumerate(parts):
                if part and part.strip():
                    display_parts.append(part.strip())
                else:
                    display_parts.append("  ")

            # Добиваем до трёх частей если нужно
            while len(display_parts) < 3:
                display_parts.append("  ")

            display_code = f"[{'.'.join(display_parts)}]"
            display_codes.append(display_code)

        if display_codes:
            self.grnti_input_edit.setText('; '.join(display_codes))
        else:
            self.grnti_input_edit.setText("[  .  .  ]")

    def load_regions(self):
        self.region_combo.clear()
        query = QSqlQuery(self.db)
        query.exec("SELECT DISTINCT region FROM Experts WHERE region IS NOT NULL AND region != '' ORDER BY region")
        while query.next():
            region = query.value(0)
            if region:
                self.region_combo.addItem(str(region))

        if self.expert_data['region']:
            region = str(self.expert_data['region'])
            index = self.region_combo.findText(region)
            if index >= 0:
                self.region_combo.setCurrentIndex(index)
            else:
                self.region_combo.setCurrentText(region)
                self.update_cities()

    def update_cities(self):
        self.city_combo.clear()
        region = self.region_combo.currentText()

        if not region:
            return

        query = QSqlQuery(self.db)
        query.prepare(
            "SELECT DISTINCT city FROM Experts WHERE region = ? AND city IS NOT NULL AND city != '' ORDER BY city")
        query.addBindValue(region)
        query.exec()

        while query.next():
            city = query.value(0)
            if city:
                self.city_combo.addItem(str(city))

        if self.expert_data['city']:
            city = str(self.expert_data['city'])
            index = self.city_combo.findText(city)
            if index >= 0:
                self.city_combo.setCurrentIndex(index)
            else:
                self.city_combo.setCurrentText(city)

    def load_grnti_data(self):
        self.load_main_grnti_rubrics()

    def load_main_grnti_rubrics(self):
        self.grnti_main_combo.clear()
        self.grnti_main_combo.addItem("-- выберите код --")
        self.grnti_extra_combo.clear()
        self.grnti_extra_combo.addItem("-- выберите код --")

        query = QSqlQuery(self.db)
        query.exec("SELECT codrub, rubrika FROM grnti ORDER BY codrub")
        while query.next():
            codrub = query.value(0)
            rubrika = query.value(1)
            if codrub is not None and rubrika is not None:
                main_code = self.format_main_code(str(codrub))
                display_text = f"{main_code} - {rubrika}"
                self.grnti_main_combo.addItem(display_text, main_code)
                self.grnti_extra_combo.addItem(display_text, main_code)

    def format_main_code(self, code):
        code = str(code).strip()
        if len(code) == 1:
            return f"0{code}"
        return code

    def on_main_grnti_changed(self):
        current_index = self.grnti_main_combo.currentIndex()
        if current_index > 0:
            main_code = self.grnti_main_combo.itemData(current_index)
            self.insert_grnti_code(main_code, "main")

    def on_extra_grnti_changed(self):
        current_index = self.grnti_extra_combo.currentIndex()
        if current_index > 0:
            extra_code = self.grnti_extra_combo.itemData(current_index)
            self.insert_grnti_code(extra_code, "extra")

    def insert_grnti_code(self, code, code_type):
        """Вставляет код в текущую позицию строки ГРНТИ"""
        current_text = self.grnti_input_edit.text()

        if code_type == "main":
            # Ищем первую позицию для основного кода
            pos = current_text.find('  .')
            if pos != -1:
                new_text = current_text[:pos] + code + current_text[pos + 2:]
                self.grnti_input_edit.setText(new_text)
        else:  # extra
            # Ищем позицию для дополнительного кода
            pos = current_text.find('.  .')
            if pos != -1:
                new_text = current_text[:pos + 1] + code + current_text[pos + 3:]
                self.grnti_input_edit.setText(new_text)
            else:
                # Пробуем найти вторую позицию
                pos = current_text.find('.  ]')
                if pos != -1:
                    new_text = current_text[:pos + 1] + code + current_text[pos + 3:]
                    self.grnti_input_edit.setText(new_text)

    def on_grnti_input_changed(self):
        """Обработчик изменения текста в поле ввода ГРНТИ"""
        current_text = self.grnti_input_edit.text()
        self.current_grnti_text = current_text

        # Автоматически добавляем новый блок при заполнении текущего
        if current_text.endswith(']') and '  .  .  ]' not in current_text:
            # Проверяем, заполнен ли последний блок
            last_block_start = current_text.rfind('; [')
            if last_block_start == -1:
                last_block_start = 0
            last_block = current_text[last_block_start:]

            # Если в блоке нет пробелов - он заполнен
            if '  ' not in last_block:
                self.grnti_input_edit.setText(current_text + '; [  .  .  ]')

    def erase_number(self):
        """Стирает последнюю введённую цифру"""
        current_text = self.grnti_input_edit.text()
        if len(current_text) > 0:
            # Удаляем последний символ, но сохраняем структуру
            new_text = current_text[:-1]
            if not new_text.endswith(']') and not new_text.endswith(';'):
                new_text += ' '
            self.grnti_input_edit.setText(new_text)

    def next_code(self):
        """Добавляет новый блок для ввода кода"""
        current_text = self.grnti_input_edit.text()
        if not current_text.endswith('; [  .  .  ]'):
            self.grnti_input_edit.setText(current_text + '; [  .  .  ]')

    def clear_grnti_codes(self):
        """Очищает все коды ГРНТИ"""
        self.grnti_input_edit.setText("[  .  .  ]")

    def format_grnti_for_db(self):
        """Форматирует строку ГРНТИ для сохранения в БД"""
        display_text = self.grnti_input_edit.text()

        # Убираем квадратные скобки и лишние пробелы
        db_text = display_text.replace('[', '').replace(']', '')
        db_text = re.sub(r'\s+', '', db_text)  # Убираем все пробелы
        db_text = re.sub(r';+', ';', db_text)  # Убираем повторяющиеся ;
        db_text = db_text.strip(';')  # Убираем ; в начале и конце

        return db_text

    def save_expert(self):
        # Сначала проверяем обязательные поля
        name = self.name_edit.text().strip()

        if not name:
            QMessageBox.warning(self, "❌ Ошибка", "Введите ФИО эксперта")
            return

        # Показываем подтверждение редактирования
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Редактирование эксперта")
        msg_box.setText("Сохранить изменения?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_yes)
        msg_box.exec()

        if msg_box.clickedButton() != btn_yes:
            return

        # Если подтверждено, сохраняем данные
        try:
            region = self.region_combo.currentText().strip()
            city = self.city_combo.currentText().strip()
            key_words = self.key_words_edit.text().strip()

            grnti = self.format_grnti_for_db()

            query = QSqlQuery(self.db)
            sql = """
                UPDATE Experts 
                SET name = ?, region = ?, city = ?, grnti = ?, key_words = ? 
                WHERE kod = ?
            """

            query.prepare(sql)
            query.addBindValue(name)
            query.addBindValue(region)
            query.addBindValue(city)
            query.addBindValue(grnti)
            query.addBindValue(key_words)
            query.addBindValue(self.expert_kod)

            if query.exec():
                self.accept()
            else:
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка сохранения: {query.lastError().text()}")

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка: {str(e)}")

    def cancel(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("❌ Отменить редактирование")
        msg_box.setText("Отменить редактирование?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_no)
        msg_box.exec()

        if msg_box.clickedButton() == btn_yes:
            self.reject()