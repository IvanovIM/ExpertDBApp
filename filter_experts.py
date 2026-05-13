# filter_experts.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QMessageBox, QGroupBox
)
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtCore import Qt, QTimer
import re


class FilterExpertsDialog(QDialog):
    def __init__(self, db: QSqlDatabase, parent=None, current_filters=None):
        super().__init__(parent)
        self.setWindowTitle("🔍 Фильтрация экспертов")
        self.db = db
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
                min-width: 80px;
                font-size: 9px;
            }
            QLineEdit, QComboBox {
                padding: 4px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                background-color: white;
                font-size: 9px;
            }
            QLineEdit:focus, QComboBox:focus {
                border-color: #3498db;
            }
            QLineEdit::placeholder {
                color: #95a5a6;
                font-style: italic;
                font-size: 8px;
            }
        """)

        self.filters_applied = False
        self.current_filters = current_filters if current_filters else {}

        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)

        # --- Код и ФИО эксперта ---
        expert_group = QGroupBox("👤 Код и ФИО")
        expert_layout = QVBoxLayout(expert_group)
        expert_layout.setSpacing(4)
        expert_layout.setContentsMargins(6, 8, 6, 6)

        # Код эксперта
        kod_row = QHBoxLayout()
        kod_row.setSpacing(5)
        kod_row.addWidget(QLabel("Код:"))
        self.kod_edit = QLineEdit()
        self.kod_edit.setPlaceholderText("код эксперта...")
        self.kod_edit.setFixedHeight(22)
        kod_row.addWidget(self.kod_edit)
        expert_layout.addLayout(kod_row)

        # ФИО эксперта
        name_row = QHBoxLayout()
        name_row.setSpacing(5)
        name_row.addWidget(QLabel("ФИО:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("ФИО эксперта...")
        self.name_edit.setFixedHeight(22)
        name_row.addWidget(self.name_edit)
        expert_layout.addLayout(name_row)

        layout.addWidget(expert_group)

        # --- Регион и город ---
        region_group = QGroupBox("🌍 Регион и город")
        region_layout = QVBoxLayout(region_group)
        region_layout.setSpacing(4)
        region_layout.setContentsMargins(6, 8, 6, 6)

        # Регион
        region_row = QHBoxLayout()
        region_row.setSpacing(5)
        region_row.addWidget(QLabel("Регион:"))
        self.region_combo = QComboBox()
        self.region_combo.setFixedHeight(22)
        self.region_combo.currentTextChanged.connect(self.on_region_changed)
        region_row.addWidget(self.region_combo)
        region_layout.addLayout(region_row)

        # Город
        city_row = QHBoxLayout()
        city_row.setSpacing(5)
        city_row.addWidget(QLabel("Город:"))
        self.city_combo = QComboBox()
        self.city_combo.setFixedHeight(22)
        city_row.addWidget(self.city_combo)
        region_layout.addLayout(city_row)

        layout.addWidget(region_group)

        # --- ГРНТИ ---
        grnti_group = QGroupBox("📚 Рубрики ГРНТИ")
        grnti_layout = QVBoxLayout(grnti_group)
        grnti_layout.setSpacing(4)
        grnti_layout.setContentsMargins(6, 8, 6, 6)

        # Основные рубрики
        main_grnti_row = QHBoxLayout()
        main_grnti_row.setSpacing(5)
        main_grnti_row.addWidget(QLabel("Основная:"))
        self.grnti_main_combo = QComboBox()
        self.grnti_main_combo.setFixedHeight(22)
        self.grnti_main_combo.currentIndexChanged.connect(self.on_main_grnti_changed)
        main_grnti_row.addWidget(self.grnti_main_combo)
        grnti_layout.addLayout(main_grnti_row)

        # Детальные коды
        detail_grnti_row = QHBoxLayout()
        detail_grnti_row.setSpacing(5)
        detail_grnti_row.addWidget(QLabel("Детальный:"))
        self.grnti_detail_combo = QComboBox()
        self.grnti_detail_combo.setFixedHeight(22)
        detail_grnti_row.addWidget(self.grnti_detail_combo)
        grnti_layout.addLayout(detail_grnti_row)

        layout.addWidget(grnti_group)

        # --- Ключевые слова ---
        keywords_group = QGroupBox("🔤 Ключевые слова")
        keywords_layout = QVBoxLayout(keywords_group)
        keywords_layout.setContentsMargins(6, 8, 6, 6)
        self.keywords_edit = QLineEdit()
        self.keywords_edit.setPlaceholderText("через запятую...")
        self.keywords_edit.setFixedHeight(22)
        keywords_layout.addWidget(self.keywords_edit)
        layout.addWidget(keywords_group)

        # --- Кнопки фильтрации ---
        btn_filter_layout = QHBoxLayout()
        btn_filter_layout.setSpacing(5)

        self.btn_apply = QPushButton("✅ Применить")
        self.btn_clear = QPushButton("🗑️ Очистить")
        self.btn_cancel = QPushButton("❌ Отменить")

        # Стили для кнопок
        apply_style = """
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

        clear_style = """
            QPushButton {
                background-color: #f39c12;
                color: white;
                padding: 5px 10px;
                font-weight: bold;
                border-radius: 3px;
                font-size: 9px;
                border: none;
            }
            QPushButton:hover {
                background-color: #e67e22;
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

        self.btn_apply.setStyleSheet(apply_style)
        self.btn_clear.setStyleSheet(clear_style)
        self.btn_cancel.setStyleSheet(cancel_style)

        self.btn_apply.setFixedHeight(25)
        self.btn_clear.setFixedHeight(25)
        self.btn_cancel.setFixedHeight(25)

        btn_filter_layout.addWidget(self.btn_apply)
        btn_filter_layout.addWidget(self.btn_clear)
        btn_filter_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_filter_layout)

        # Подключаем сигналы
        self.btn_apply.clicked.connect(self.apply_filters_with_confirmation)
        self.btn_clear.clicked.connect(self.clear_filters)
        self.btn_cancel.clicked.connect(self.cancel_with_confirmation)
        self.region_combo.currentTextChanged.connect(self.on_region_changed)

        # Загружаем данные
        self.load_initial_data()
        self.restore_previous_filters()

    def load_initial_data(self):
        self.load_regions()
        self.load_grnti_data()

    def restore_previous_filters(self):
        if not self.current_filters:
            return

        if 'kod' in self.current_filters:
            self.kod_edit.setText(self.current_filters['kod'])

        if 'name' in self.current_filters:
            self.name_edit.setText(self.current_filters['name'])

        if 'region' in self.current_filters:
            region = self.current_filters['region']
            index = self.region_combo.findText(region)
            if index >= 0:
                self.region_combo.setCurrentIndex(index)
            else:
                self.region_combo.setCurrentText(region)
                self.on_region_changed(region)

        if 'city' in self.current_filters:
            city = self.current_filters['city']
            QTimer.singleShot(100, lambda: self.set_city_value(city))

        if 'grnti_main' in self.current_filters:
            main_code = self.current_filters['grnti_main']
            QTimer.singleShot(150, lambda: self.set_main_grnti_value(main_code))

        if 'grnti_detail' in self.current_filters:
            grnti_code = self.current_filters['grnti_detail']
            QTimer.singleShot(200, lambda: self.set_grnti_detail_value(grnti_code))

        if 'keywords' in self.current_filters:
            self.keywords_edit.setText(self.current_filters['keywords'])

    def set_city_value(self, city):
        index = self.city_combo.findText(city)
        if index >= 0:
            self.city_combo.setCurrentIndex(index)
        else:
            self.city_combo.setCurrentText(city)

    def set_main_grnti_value(self, main_code):
        for i in range(self.grnti_main_combo.count()):
            item_data = self.grnti_main_combo.itemData(i)
            if item_data == main_code:
                self.grnti_main_combo.setCurrentIndex(i)
                break

    def set_grnti_detail_value(self, grnti_code):
        index = self.grnti_detail_combo.findText(grnti_code)
        if index >= 0:
            self.grnti_detail_combo.setCurrentIndex(index)
        else:
            self.grnti_detail_combo.setCurrentText(grnti_code)

    def load_regions(self):
        self.region_combo.clear()
        self.region_combo.addItem("")

        query = QSqlQuery(self.db)
        success = query.exec("""
            SELECT DISTINCT region 
            FROM Experts 
            WHERE region IS NOT NULL AND region != '' 
            ORDER BY region
        """)

        if success:
            while query.next():
                region = query.value(0)
                if region and str(region).strip():
                    self.region_combo.addItem(str(region).strip())

    def on_region_changed(self, region):
        self.city_combo.clear()
        self.city_combo.addItem("")

        if not region:
            return

        query = QSqlQuery(self.db)
        query.prepare("""
            SELECT DISTINCT city 
            FROM Experts 
            WHERE region = ? AND city IS NOT NULL AND city != '' 
            ORDER BY city
        """)
        query.addBindValue(region)

        if query.exec():
            while query.next():
                city = query.value(0)
                if city and str(city).strip():
                    self.city_combo.addItem(str(city).strip())

    def load_grnti_data(self):
        self.load_main_grnti_rubrics()
        self.load_all_detailed_grnti_codes()

    def load_main_grnti_rubrics(self):
        self.grnti_main_combo.clear()
        self.grnti_main_combo.addItem("")

        query = QSqlQuery(self.db)
        query.exec("SELECT codrub, rubrika FROM grnti ORDER BY codrub")

        while query.next():
            codrub = query.value(0)
            rubrika = query.value(1)
            if codrub is not None and rubrika is not None:
                main_code = self.format_main_code(str(codrub))
                display_text = f"{main_code} - {rubrika}"
                self.grnti_main_combo.addItem(display_text, main_code)

    def format_main_code(self, code):
        code = str(code).strip()
        if len(code) == 1:
            return f"0{code}"
        return code

    def load_all_detailed_grnti_codes(self):
        self.all_detailed_codes = []

        query = QSqlQuery(self.db)
        query.exec("""
            SELECT DISTINCT grnti 
            FROM Experts 
            WHERE grnti IS NOT NULL 
            AND grnti != '' 
            ORDER BY grnti
        """)

        while query.next():
            grnti_code = query.value(0)
            if grnti_code and str(grnti_code).strip():
                code_str = str(grnti_code).strip()
                normalized_code = self.normalize_grnti_code(code_str)
                if normalized_code:
                    self.all_detailed_codes.append({
                        'original': code_str,
                        'normalized': normalized_code
                    })

    def normalize_grnti_code(self, code):
        normalized = re.sub(r'[,\s;]+', '.', str(code))
        normalized = normalized.strip('.')
        normalized = re.sub(r'\.+', '.', normalized)
        return normalized

    def extract_code_parts(self, normalized_code):
        parts = normalized_code.split('.')
        code_parts = []
        for part in parts:
            if part:
                if len(part) == 1:
                    formatted_part = f"0{part}"
                elif len(part) == 2:
                    formatted_part = part
                else:
                    for i in range(0, len(part), 2):
                        chunk = part[i:i + 2]
                        if len(chunk) == 1:
                            formatted_chunk = f"0{chunk}"
                        else:
                            formatted_chunk = chunk
                        code_parts.append(formatted_chunk)
                    continue
                code_parts.append(formatted_part)
        return code_parts

    def load_filtered_detailed_codes(self, main_code):
        self.grnti_detail_combo.clear()
        self.grnti_detail_combo.addItem("")

        if not main_code:
            return

        filtered_codes = []
        for code_info in self.all_detailed_codes:
            normalized_code = code_info['normalized']
            code_parts = self.extract_code_parts(normalized_code)
            if main_code in code_parts:
                filtered_codes.append(code_info['original'])

        filtered_codes.sort()
        for code in filtered_codes:
            self.grnti_detail_combo.addItem(code)

    def on_main_grnti_changed(self):
        current_index = self.grnti_main_combo.currentIndex()
        if current_index > 0:
            main_code = self.grnti_main_combo.itemData(current_index)
            self.load_filtered_detailed_codes(main_code)
        else:
            self.grnti_detail_combo.clear()
            self.grnti_detail_combo.addItem("")

    def apply_filters_with_confirmation(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Применить фильтры")
        msg_box.setText("Применить фильтр?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_yes)
        msg_box.exec()

        if msg_box.clickedButton() == btn_yes:
            self.apply_filters()

    def apply_filters(self):
        self.current_filters = {}

        kod_filter = self.kod_edit.text().strip()
        if kod_filter:
            self.current_filters['kod'] = kod_filter

        name_filter = self.name_edit.text().strip()
        if name_filter:
            self.current_filters['name'] = name_filter

        region_filter = self.region_combo.currentText().strip()
        if region_filter:
            self.current_filters['region'] = region_filter

        city_filter = self.city_combo.currentText().strip()
        if city_filter:
            self.current_filters['city'] = city_filter

        current_main_index = self.grnti_main_combo.currentIndex()
        if current_main_index > 0:
            main_code = self.grnti_main_combo.itemData(current_main_index)
            if main_code:
                self.current_filters['grnti_main'] = main_code

        grnti_detail_filter = self.grnti_detail_combo.currentText().strip()
        if grnti_detail_filter:
            self.current_filters['grnti_detail'] = grnti_detail_filter

        keywords_filter = self.keywords_edit.text().strip()
        if keywords_filter:
            self.current_filters['keywords'] = keywords_filter

        self.filters_applied = True
        self.accept()

    def cancel_with_confirmation(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Отменить")
        msg_box.setText("Отменить?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_yes)
        msg_box.exec()

        if msg_box.clickedButton() == btn_yes:
            self.reject()

    def clear_filters(self):
        self.kod_edit.clear()
        self.name_edit.clear()
        self.region_combo.setCurrentIndex(0)
        self.city_combo.clear()
        self.city_combo.addItem("")
        self.grnti_main_combo.setCurrentIndex(0)
        self.grnti_detail_combo.clear()
        self.grnti_detail_combo.addItem("")
        self.keywords_edit.clear()
        self.current_filters = {}
    def get_filtered_expert_codes(self):
        """Возвращает список kod экспертов по текущим фильтрам.

        Для текстовых полей (ФИО, ключевые слова) поиск выполняется без учета регистра
        (включая кириллицу) через Python `casefold()`.
        """
        if not self.current_filters:
            return []

        # Текстовые фильтры (делаем без учета регистра)
        name_filter = self.current_filters.get('name')
        keywords_filter = self.current_filters.get('keywords')

        name_cf = name_filter.casefold() if isinstance(name_filter, str) and name_filter else ""
        kw_cf = keywords_filter.casefold() if isinstance(keywords_filter, str) and keywords_filter else ""

        # Остальные фильтры оставляем как в исходной логике (точные совпадения/LIKE)
        where_conditions = []
        bind_values = []

        if 'kod' in self.current_filters:
            where_conditions.append("kod = ?")
            bind_values.append(self.current_filters['kod'])

        if 'region' in self.current_filters:
            where_conditions.append("region = ?")
            bind_values.append(self.current_filters['region'])

        if 'city' in self.current_filters:
            where_conditions.append("city = ?")
            bind_values.append(self.current_filters['city'])

        if 'grnti_main' in self.current_filters:
            main_code = self.current_filters['grnti_main']
            where_conditions.append("grnti LIKE ?")
            bind_values.append(f"%{main_code}%")

        if 'grnti_detail' in self.current_filters:
            where_conditions.append("grnti LIKE ?")
            bind_values.append(f"%{self.current_filters['grnti_detail']}%")

        # Получаем кандидатов и фильтруем по name/key_words без учета регистра
        sql = "SELECT kod, name, key_words FROM Experts"
        if where_conditions:
            sql += " WHERE " + " AND ".join(where_conditions)

        query = QSqlQuery(self.db)
        query.prepare(sql)
        for value in bind_values:
            query.addBindValue(value)

        expert_codes = []
        if query.exec():
            while query.next():
                kod = query.value(0)
                name = query.value(1)
                key_words = query.value(2)

                if name_cf:
                    if name is None or name_cf not in str(name).casefold():
                        continue

                if kw_cf:
                    if key_words is None or kw_cf not in str(key_words).casefold():
                        continue

                expert_codes.append(kod)

        return expert_codes
    def get_filter_sql(self):
        if not self.current_filters:
            return "", []

        # Если есть текстовые фильтры (ФИО/ключевые слова) — строим условие через список kod,
        # чтобы сделать поиск без учета регистра (включая кириллицу).
        if 'name' in self.current_filters or 'keywords' in self.current_filters:
            codes = self.get_filtered_expert_codes()
            if not codes:
                return "1=0", []

            # На случай очень больших списков (ограничение на число параметров SQLite)
            if len(codes) > 900:
                safe_codes = []
                for c in codes:
                    try:
                        safe_codes.append(str(int(c)))
                    except Exception:
                        safe_codes.append("'" + str(c).replace("'", "''") + "'")
                return f"kod IN ({','.join(safe_codes)})", []

            placeholders = ",".join(["?"] * len(codes))
            return f"kod IN ({placeholders})", codes

        # Без текстовых фильтров — исходная SQL-логика (не меняем поведение)
        where_conditions = []
        bind_values = []

        if 'kod' in self.current_filters:
            where_conditions.append("kod = ?")
            bind_values.append(self.current_filters['kod'])

        if 'name' in self.current_filters:
            where_conditions.append("name LIKE ?")
            bind_values.append(f"%{self.current_filters['name']}%")

        if 'region' in self.current_filters:
            where_conditions.append("region = ?")
            bind_values.append(self.current_filters['region'])

        if 'city' in self.current_filters:
            where_conditions.append("city = ?")
            bind_values.append(self.current_filters['city'])

        if 'grnti_main' in self.current_filters:
            main_code = self.current_filters['grnti_main']
            where_conditions.append("grnti LIKE ?")
            bind_values.append(f"%{main_code}%")

        if 'grnti_detail' in self.current_filters:
            where_conditions.append("grnti LIKE ?")
            bind_values.append(f"%{self.current_filters['grnti_detail']}%")

        if 'keywords' in self.current_filters:
            where_conditions.append("key_words LIKE ?")
            bind_values.append(f"%{self.current_filters['keywords']}%")

        where_clause = " AND ".join(where_conditions) if where_conditions else ""
        return where_clause, bind_values


    def get_current_filters(self):
        return self.current_filters