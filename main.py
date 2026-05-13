from PyQt6.QtWidgets import (QApplication, QMenu, QMainWindow, QWidget,
                             QVBoxLayout, QHBoxLayout, QTableView,
                             QPushButton, QMessageBox, QInputDialog, QStackedWidget)
from PyQt6.QtSql import *
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QPalette, QColor, QDesktopServices
from add_expert import AddExpertDialog
from edit_expert import EditExpertDialog
from filter_experts import FilterExpertsDialog
from group_viewer import GroupViewerDialog
from group_list_widget import GroupListWidget
from expert_card import ExpertCardDialog
from pathlib import Path
import sys
import os

db_name = 'databases/mydb.db'

app = QApplication([])

# Устанавливаем стиль для всего приложения
app.setStyle("Fusion")

# Настраиваем цветовую палитру
palette = QPalette()
palette.setColor(QPalette.ColorRole.Window, QColor(240, 245, 249))
palette.setColor(QPalette.ColorRole.WindowText, QColor(44, 62, 80))
palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.AlternateBase, QColor(248, 249, 250))
palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.ToolTipText, QColor(44, 62, 80))
palette.setColor(QPalette.ColorRole.Text, QColor(44, 62, 80))
palette.setColor(QPalette.ColorRole.Button, QColor(52, 152, 219))
palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))
palette.setColor(QPalette.ColorRole.Highlight, QColor(41, 128, 185))
palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
app.setPalette(palette)

# Стиль для приложения
app.setStyleSheet("""
    QMainWindow {
        background-color: #f0f5f9;
    }

    QPushButton {
        background-color: #3498db;
        color: white;
        border: none;
        padding: 6px 10px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 11px;
        min-height: 18px;
    }

    QPushButton:hover {
        background-color: #2980b9;
    }

    QPushButton:pressed {
        background-color: #21618c;
    }

    QPushButton:disabled {
        background-color: #bdc3c7;
        color: #7f8c8d;
    }

    QTableView {
        background-color: white;
        alternate-background-color: #f8f9fa;
        selection-background-color: #d6eaf8;
        border: 1px solid #bdc3c7;
        border-radius: 6px;
        gridline-color: #ecf0f1;
    }

    QTableView::item {
        padding: 6px;
        border-bottom: 1px solid #ecf0f1;
    }

    QTableView::item:selected {
        background-color: #3498db;
        color: white;
    }

    QHeaderView::section {
        background-color: #2c3e50;
        color: white;
        padding: 8px;
        border: none;
        font-weight: bold;
    }

    QMenuBar {
        background-color: #2c3e50;
        color: white;
    }

    QMenuBar::item {
        background-color: #2c3e50;
        color: white;
        padding: 8px 16px;
    }

    QMenuBar::item:selected {
        background-color: #3498db;
    }

    QMenu {
        background-color: white;
        border: 1px solid #bdc3c7;
        border-radius: 6px;
    }

    QMenu::item {
        padding: 8px 24px;
        color: #2c3e50;
    }

    QMenu::item:selected {
        background-color: #3498db;
        color: white;
    }
""")

FIELD_TRANSLATIONS = {
    "id": "ID", "name": "ФИО эксперта", "specialty": "Специализация",
    "kod": "Код", "region": "Регион", "city": "Город",
    "grnti": "ГРНТИ", "key_words": "Ключевые слова", "take_part": "Участие",
    "input_date": "Дата ввода", "code": "Код", "title": "Название",
    "codrub": "Код рубрики", "rubrika": "Рубрика", "oblname": "Область",
    "group_id": "ID группы", "group_name": "Название группы",
    "created_date": "Дата создания", "expert_kod": "Код эксперта",
    "created_at": "Дата создания", "approved": "Статус"
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎓 Система управления экспертами")
        self.resize(1200, 800)
        self.active_filter = None
        self.current_table = "Experts"
        self.filtered_expert_codes = []
        self.current_group_id = None
        self.current_group_name = None
        self.current_filters = {}

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        self.create_buttons(layout)

        # Создаем stacked widget для переключения между таблицей и списком групп
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)

        # Виджет для обычных таблиц
        self.table_view_widget = QWidget()
        table_layout = QVBoxLayout(self.table_view_widget)
        table_layout.setContentsMargins(5, 5, 5, 5)

        self.tableView = QTableView()
        self.tableView.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)

        # Настройка отображения таблицы
        self.tableView.setAlternatingRowColors(True)
        self.tableView.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.tableView.setSelectionMode(QTableView.SelectionMode.SingleSelection)

        table_layout.addWidget(self.tableView)

        # Виджет для списка групп
        self.group_list_widget = GroupListWidget(QSqlDatabase.database())

        # Добавляем виджеты в stacked widget
        self.stacked_widget.addWidget(self.table_view_widget)  # index 0
        self.stacked_widget.addWidget(self.group_list_widget)  # index 1

        self.init_database()

    def create_buttons(self, layout):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(4)  # Уменьшаем расстояние между кнопками

        # Кнопка "Данные" с улучшенным стилем
        self.pushButton1 = QPushButton("📊 Данные")
        self.pushButton1.setStyleSheet("""
            QPushButton {
                background-color: #2c3e50;
                color: white;
                padding: 6px 12px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:pressed {
                background-color: #1c2833;
            }
        """)

        self.menu = QMenu()
        self.menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 2px solid #3498db;
                border-radius: 8px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                border-radius: 4px;
                margin: 2px;
            }
            QMenu::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)

        self.action_experts = self.menu.addAction("👨‍🎓 ЭКСПЕРТЫ")
        self.action_groups = self.menu.addAction("👥 Группы Экспертов")
        self.action_grnti = self.menu.addAction("📚 ГРНТИ")
        self.action_region = self.menu.addAction("🌍 Регион")
        self.pushButton1.setMenu(self.menu)
        button_layout.addWidget(self.pushButton1)

        # Кнопка "Назад"
        self.btn_back = QPushButton("🔙 Назад к списку групп")
        self.btn_back.setVisible(False)
        self.btn_back.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        button_layout.addWidget(self.btn_back)

        # Основные кнопки действий (компактные с полными текстами)
        self.btnAdd = QPushButton("➕ Добавить")
        self.btnEdit = QPushButton("✏️ Редактировать")
        self.btnDelete = QPushButton("🗑️ Удалить")
        self.btnFilter = QPushButton("🔍 Фильтр")
        self.btnChangeFilter = QPushButton("✏️ Изменить фильтр")
        self.btnCreateGroup = QPushButton("👥 Создать группу")
        self.btnAddToGroup = QPushButton("➕ Присоединить к группе")
        self.btnPrintGroup = QPushButton("🖨️ Печать группы")
        self.btnSaveGroupAs = QPushButton("✏️ Переименовать группу")
        self.btnFixGroup = QPushButton("📌 Зафиксировать группу")
        self.btnUnfixGroup = QPushButton("🔓 Снять фиксацию с группы")

        # Специальные стили для кнопок фильтрации
        filter_style = """
            QPushButton {
                background-color: #27ae60;
                color: white;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """

        self.btnFilter.setStyleSheet(filter_style)
        self.btnChangeFilter.setStyleSheet(filter_style)
        self.btnCreateGroup.setStyleSheet(filter_style)
        self.btnAddToGroup.setStyleSheet(filter_style)
        self.btnPrintGroup.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        self.btnSaveGroupAs.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.btnFixGroup.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.btnUnfixGroup.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)

        # Добавляем все кнопки в layout
        buttons = [
            self.btnAdd, self.btnEdit, self.btnDelete, self.btnFilter,
            self.btnChangeFilter, self.btnCreateGroup, self.btnAddToGroup,
            self.btnPrintGroup, self.btnSaveGroupAs, self.btnFixGroup,
            self.btnUnfixGroup
        ]

        for button in buttons:
            button_layout.addWidget(button)

        self.btnHelp = QPushButton("❓ Помощь")
        # Кнопка использует общий стиль приложения (см. app.setStyleSheet)
        button_layout.addWidget(self.btnHelp)

        self.btnClearFilter = QPushButton("❌ Отменить фильтр")
        self.btnClearFilter.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        button_layout.addWidget(self.btnClearFilter)

        button_layout.addStretch()
        layout.addLayout(button_layout)

    def init_database(self):
        if not self.connect_db(db_name):
            sys.exit(-1)
        else:
            print('connection OK')

        self.create_tables()
        self.check_database_integrity()
        self.connect_handlers()
        self.show_table("Experts")
        self.update_buttons_visibility()

    def connect_db(self, db_name):
        db = QSqlDatabase.addDatabase('QSQLITE')
        db.setDatabaseName(db_name)
        if not db.open():
            print('Не удалось подключиться к базе')
            return False
        return db

    def create_tables(self):
        query = QSqlQuery()
        query.exec("""
            CREATE TABLE IF NOT EXISTS ExpertGroups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TEXT,
                approved INTEGER DEFAULT 0
            )
        """)
        query.exec("""
            CREATE TABLE IF NOT EXISTS GroupExperts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER,
                expert_kod INTEGER,
                FOREIGN KEY (group_id) REFERENCES ExpertGroups (id) ON DELETE CASCADE
            )
        """)

    def check_database_integrity(self):
        query = QSqlQuery()
        query.exec("PRAGMA integrity_check;")
        if query.next():
            result = query.value(0)
            if result != "ok":
                print("Проблемы с базой:", result)
            else:
                print("Целостность базы в порядке")

    def connect_handlers(self):
        self.action_experts.triggered.connect(lambda: self.show_table("Experts"))
        self.action_groups.triggered.connect(self.show_groups_list)
        self.action_grnti.triggered.connect(lambda: self.show_table("grnti"))
        self.action_region.triggered.connect(lambda: self.show_table("Reg_obl_city"))

        self.btnAdd.clicked.connect(self.on_add_click)
        self.btnEdit.clicked.connect(self.on_edit_click)
        self.btnDelete.clicked.connect(self.on_delete_click)
        self.btnFilter.clicked.connect(self.on_filter_experts)
        self.btnChangeFilter.clicked.connect(self.on_change_filter)
        self.btnClearFilter.clicked.connect(self.clear_filter)
        self.btnCreateGroup.clicked.connect(self.create_group_from_filter)
        self.btnAddToGroup.clicked.connect(self.add_to_existing_group)
        self.btnPrintGroup.clicked.connect(self.print_current_group)
        self.btnSaveGroupAs.clicked.connect(self.save_group_as)
        self.btnFixGroup.clicked.connect(self.fix_group_participation)
        self.btnUnfixGroup.clicked.connect(self.unfix_group_participation)
        self.btn_back.clicked.connect(self.show_groups_list)
        self.btnHelp.clicked.connect(self.open_help_doc)

        # Двойной клик по эксперту -> карточка эксперта
        self.tableView.doubleClicked.connect(self.on_table_double_clicked)

        # Подключаем сигнал от виджета групп
        self.group_list_widget.group_selected.connect(self.on_group_selected)


    def _app_dir(self) -> Path:
        """Папка приложения (корректно работает и в .exe, и при запуске из исходников)."""
        if getattr(sys, "frozen", False):
            return Path(sys.executable).resolve().parent
        return Path(__file__).resolve().parent

    def open_help_doc(self):
        """Открывает Word-файл отчёта/помощи Otchet CYBD.docx."""
        help_path = self._app_dir() / "Otchet CYBD.docx"

        if not help_path.exists():
            QMessageBox.warning(self, "❓ Помощь", f"Файл не найден:\n{help_path}")
            return

        try:
            ok = QDesktopServices.openUrl(QUrl.fromLocalFile(str(help_path)))
            # На всякий случай для Windows
            if not ok and hasattr(os, "startfile"):
                os.startfile(str(help_path))
        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Не удалось открыть файл помощи:\n{e}")

    def show_table(self, table_name):
        """Показывает таблицу в основном виде"""
        self.stacked_widget.setCurrentIndex(0)
        self.current_table = table_name
        self.current_group_id = None
        self.current_group_name = None

        # Если переключаемся на таблицу Experts через меню "Данные", сбрасываем фильтры
        if table_name == "Experts":
            self.active_filter = None
            self.current_filters = {}
            self.filtered_expert_codes = []

        self.load_table(table_name)

        # Обновляем заголовок окна в зависимости от раздела
        section_map = {
            "Experts": "Эксперты",
            "grnti": "ГРНТИ",
            "Reg_obl_city": "Регион",
        }
        suffix = section_map.get(table_name)
        if suffix:
            self.setWindowTitle(f"🎓 Система управления экспертами - {suffix}")
        else:
            self.setWindowTitle("🎓 Система управления экспертами")

        self.update_buttons_visibility()

    def show_groups_list(self):
        """Показывает список групп вместо таблицы"""
        self.stacked_widget.setCurrentIndex(1)
        self.current_table = "ExpertGroups"
        self.current_group_id = None
        self.current_group_name = None
        self.setWindowTitle("🎓 Система управления экспертами - Группы")
        self.update_buttons_visibility()

    def on_group_selected(self, group_id, group_name):
        """Обработчик выбора группы из списка - показываем таблицу с экспертами группы"""
        self.show_group_experts_table(group_id, group_name)

    def show_group_experts_table(self, group_id, group_name):
        """Показывает таблицу с экспертами выбранной группы"""
        # Переключаемся на табличный вид
        self.stacked_widget.setCurrentIndex(0)
        self.current_table = f"group_{group_id}"
        self.current_group_id = group_id
        self.current_group_name = group_name

        # Создаем модель запроса для показа экспертов группы
        model = QSqlQueryModel()
        query = QSqlQuery()

        # SQL запрос для получения экспертов группы
        sql = """
            SELECT e.kod, e.name, e.region, e.city, e.grnti, e.key_words, e.take_part, e.input_date
            FROM Experts e
            JOIN GroupExperts ge ON e.kod = ge.expert_kod
            WHERE ge.group_id = ?
            ORDER BY e.name
        """

        query.prepare(sql)
        query.addBindValue(group_id)

        if query.exec():
            model.setQuery(query)

            # Устанавливаем заголовки колонок
            headers = ["Код", "ФИО эксперта", "Регион", "Город", "ГРНТИ", "Ключевые слова", "Участие", "Дата ввода"]
            for i, header in enumerate(headers):
                model.setHeaderData(i, Qt.Orientation.Horizontal, header)

            self.tableView.setModel(model)
            self.tableView.setSortingEnabled(True)

            # Автоматическое подстраивание ширины столбцов
            self.adjust_table_columns()

            # Обновляем заголовок окна
            self.setWindowTitle(f"🎓 Система управления экспертами - Группа: {group_name}")

            # Обновляем видимость кнопок
            self.update_buttons_visibility()
        else:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки группы: {query.lastError().text()}")

    def load_table(self, table_name):
        model = QSqlTableModel(None, QSqlDatabase.database())
        model.setTable(table_name)
        model.setEditStrategy(QSqlTableModel.EditStrategy.OnFieldChange)
        model.select()

        record = model.record()
        for i in range(record.count()):
            field_name = record.fieldName(i)
            if field_name in FIELD_TRANSLATIONS:
                model.setHeaderData(i, Qt.Orientation.Horizontal, FIELD_TRANSLATIONS[field_name])
            else:
                model.setHeaderData(i, Qt.Orientation.Horizontal, field_name)

        self.tableView.setModel(model)
        self.tableView.setSortingEnabled(True)

        # Автоматическое подстраивание ширины столбцов под содержимое
        self.adjust_table_columns()

        return model

    def adjust_table_columns(self):
        """Автоматически подстраивает ширину столбцов под содержимое"""
        self.tableView.resizeColumnsToContents()

        # Добавляем небольшой отступ к ширине столбцов для лучшего отображения
        header = self.tableView.horizontalHeader()
        for column in range(self.tableView.model().columnCount()):
            current_width = header.sectionSize(column)
            header.resizeSection(column, current_width + 20)  # +20 пикселей для отступа

    def update_buttons_visibility(self):
        """Обновляет видимость кнопок в зависимости от текущего вида"""
        is_table_view = self.stacked_widget.currentIndex() == 0
        is_groups_list = self.stacked_widget.currentIndex() == 1
        is_experts_table = is_table_view and self.current_table == "Experts"
        is_group_table = is_table_view and self.current_table.startswith("group_")
        has_active_filter = self.active_filter is not None

        # Кнопка "Назад" видна только когда просматриваем таблицу группы
        self.btn_back.setVisible(is_group_table)

        self.btnAdd.setVisible(is_experts_table)
        self.btnEdit.setVisible(is_table_view and (self.current_table == "Experts" or is_group_table))
        self.btnDelete.setVisible(is_table_view and (self.current_table == "Experts" or is_group_table))

        # Логика отображения кнопок фильтрации:
        # - "Фильтр" показывается когда нет активного фильтра
        # - "Изменить фильтр" показывается когда есть активный фильтр
        # - "Присоединить к группе" показывается когда есть активный фильтр
        # - "Печать группы", "Переименовать группу", "Зафиксировать группу" и "Снять фиксацию" показываются когда просматриваем таблицу группы
        self.btnFilter.setVisible(is_experts_table and not has_active_filter)
        self.btnChangeFilter.setVisible(is_experts_table and has_active_filter)
        self.btnCreateGroup.setVisible(is_experts_table and has_active_filter)
        self.btnAddToGroup.setVisible(is_experts_table and has_active_filter)
        self.btnPrintGroup.setVisible(is_group_table)
        self.btnSaveGroupAs.setVisible(is_group_table)
        self.btnFixGroup.setVisible(is_group_table)
        self.btnUnfixGroup.setVisible(is_group_table)
        self.btnClearFilter.setVisible(is_experts_table and has_active_filter)

    def fix_group_participation(self):
        """Зафиксировать участие группы - увеличивает счетчик участия для всех экспертов группы"""
        if not self.current_group_id or not self.current_group_name:
            QMessageBox.warning(self, "Ошибка", "Не выбрана группа для фиксации")
            return

        # Подтверждение действия
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Зафиксировать участие группы")
        msg_box.setText(f"Зафиксировать участие группы '{self.current_group_name}'?\n\n"
                        f"Это увеличит счетчик 'Участие' на 1 для всех экспертов в группе.")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_no)
        msg_box.exec()

        if msg_box.clickedButton() != btn_yes:
            return

        try:
            # Получаем список экспертов в группе
            query = QSqlQuery()
            query.prepare("""
                SELECT expert_kod 
                FROM GroupExperts 
                WHERE group_id = ?
            """)
            query.addBindValue(self.current_group_id)

            expert_codes = []
            if query.exec():
                while query.next():
                    expert_codes.append(query.value(0))

            if not expert_codes:
                QMessageBox.warning(self, "Ошибка", "В группе нет экспертов")
                return

            # Обновляем счетчик участия для каждого эксперта
            updated_count = 0
            for expert_code in expert_codes:
                update_query = QSqlQuery()
                update_query.prepare("""
                    UPDATE Experts 
                    SET take_part = COALESCE(take_part, 0) + 1 
                    WHERE kod = ?
                """)
                update_query.addBindValue(expert_code)

                if update_query.exec():
                    updated_count += 1
                else:
                    print(f"Ошибка обновления для эксперта {expert_code}: {update_query.lastError().text()}")

            # Обновляем текущее отображение таблицы
            if self.current_group_id and self.current_group_name:
                self.show_group_experts_table(self.current_group_id, self.current_group_name)

            # Обновляем основную таблицу экспертов если она открыта
            if self.stacked_widget.currentIndex() == 0 and self.current_table == "Experts":
                self.load_table("Experts")

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка при фиксации участия группы: {str(e)}")

    def unfix_group_participation(self):
        """Снять фиксацию с группы - уменьшает счетчик участия для всех экспертов группы"""
        if not self.current_group_id or not self.current_group_name:
            QMessageBox.warning(self, "Ошибка", "Не выбрана группа для снятия фиксации")
            return

        # Подтверждение действия
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Снять фиксацию с группы")
        msg_box.setText(f"Снять фиксацию с группы '{self.current_group_name}'?\n\n"
                        f"Это уменьшит счетчик 'Участие' на 1 для всех экспертов в группе.\n"
                        f"Значение не может стать меньше 0.")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("✅ Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("❌ Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_no)
        msg_box.exec()

        if msg_box.clickedButton() != btn_yes:
            return

        try:
            # Получаем список экспертов в группе
            query = QSqlQuery()
            query.prepare("""
                SELECT expert_kod 
                FROM GroupExperts 
                WHERE group_id = ?
            """)
            query.addBindValue(self.current_group_id)

            expert_codes = []
            if query.exec():
                while query.next():
                    expert_codes.append(query.value(0))

            if not expert_codes:
                QMessageBox.warning(self, "Ошибка", "В группе нет экспертов")
                return

            # Обновляем счетчик участия для каждого эксперта
            updated_count = 0
            for expert_code in expert_codes:
                update_query = QSqlQuery()
                update_query.prepare("""
                    UPDATE Experts 
                    SET take_part = CASE 
                        WHEN COALESCE(take_part, 0) > 0 THEN COALESCE(take_part, 0) - 1 
                        ELSE 0 
                    END
                    WHERE kod = ?
                """)
                update_query.addBindValue(expert_code)

                if update_query.exec():
                    updated_count += 1
                else:
                    print(f"Ошибка обновления для эксперта {expert_code}: {update_query.lastError().text()}")

            # Обновляем текущее отображение таблицы
            if self.current_group_id and self.current_group_name:
                self.show_group_experts_table(self.current_group_id, self.current_group_name)

            # Обновляем основную таблицу экспертов если она открыта
            if self.stacked_widget.currentIndex() == 0 and self.current_table == "Experts":
                self.load_table("Experts")

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка при снятии фиксации с группы: {str(e)}")

    def save_group_as(self):
        """Переименовывает текущую группу"""
        if not self.current_group_id or not self.current_group_name:
            QMessageBox.warning(self, "Ошибка", "Не выбрана группа для переименования")
            return

        # Запрашиваем новое название группы
        new_name, ok = QInputDialog.getText(
            self,
            "Переименовать группу",
            "Введите новое название группы:",
            text=self.current_group_name
        )

        if not ok or not new_name.strip():
            return

        new_name = new_name.strip()

        # Если название не изменилось, ничего не делаем
        if new_name == self.current_group_name:
            return

        # Проверяем, нет ли уже группы с таким названием
        query = QSqlQuery()
        query.prepare("SELECT id FROM ExpertGroups WHERE name = ? AND id != ?")
        query.addBindValue(new_name)
        query.addBindValue(self.current_group_id)

        if query.exec() and query.next():
            QMessageBox.warning(self, "Ошибка", f"Группа с названием '{new_name}' уже существует")
            return

        try:
            # Обновляем название группы
            query = QSqlQuery()
            query.prepare("UPDATE ExpertGroups SET name = ? WHERE id = ?")
            query.addBindValue(new_name)
            query.addBindValue(self.current_group_id)

            if query.exec():
                # Обновляем текущее название и заголовок окна
                self.current_group_name = new_name
                self.setWindowTitle(f"🎓 Система управления экспертами - Группа: {new_name}")

                # Обновляем список групп
                self.group_list_widget.load_groups()

            else:
                QMessageBox.critical(self, "❌ Ошибка", f"Ошибка переименования группы: {query.lastError().text()}")

        except Exception as e:
            QMessageBox.critical(self, "❌ Ошибка", f"Ошибка при переименовании группы: {str(e)}")

    def print_current_group(self):
        """Печатает текущую группу в текстовый файл"""
        if not self.current_group_id or not self.current_group_name:
            QMessageBox.warning(self, "Ошибка", "Не выбрана группа для печати")
            return

        try:
            from datetime import datetime
            from PyQt6.QtWidgets import QFileDialog

            # Получаем информацию о группе
            query = QSqlQuery()
            query.prepare("SELECT name, created_at FROM ExpertGroups WHERE id = ?")
            query.addBindValue(self.current_group_id)

            if not query.exec() or not query.next():
                QMessageBox.critical(self, "Ошибка", "Не удалось получить информацию о группе")
                return

            group_name = query.value(0)
            created_at = query.value(1)

            # Получаем список экспертов в группе
            experts_query = QSqlQuery()
            experts_query.prepare("""
                SELECT e.kod, e.name, e.region, e.city, e.grnti, e.key_words, e.take_part
                FROM Experts e
                JOIN GroupExperts ge ON e.kod = ge.expert_kod
                WHERE ge.group_id = ?
                ORDER BY e.name
            """)
            experts_query.addBindValue(self.current_group_id)

            experts_data = []
            if experts_query.exec():
                while experts_query.next():
                    experts_data.append({
                        'kod': experts_query.value(0),
                        'name': experts_query.value(1),
                        'region': experts_query.value(2),
                        'city': experts_query.value(3),
                        'grnti': experts_query.value(4),
                        'key_words': experts_query.value(5),
                        'take_part': experts_query.value(6)
                    })

            # Диалог выбора файла
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить список группы для печати",
                f"группа_{group_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                "Текстовые файлы (*.txt);;Все файлы (*)"
            )

            if not file_path:
                return

            # Создаем содержимое файла в виде таблицы
            content = f"ГРУППА ЭКСПЕРТОВ: {group_name}\n"
            content += "=" * 100 + "\n"
            content += f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
            content += f"Дата создания группы: {created_at}\n"
            content += f"Количество экспертов в группе: {len(experts_data)}\n"
            content += "=" * 100 + "\n\n"

            # Создаем таблицу
            # Заголовки таблицы
            content += f"{'№':<3} {'Код':<8} {'ФИО эксперта':<30} {'Регион':<15} {'Город':<15} {'Участие':<8} {'ГРНТИ':<15} {'Ключевые слова':<20}\n"
            content += "-" * 100 + "\n"

            # Данные таблицы
            for i, expert in enumerate(experts_data, 1):
                kod = str(expert['kod'])[:7] if expert['kod'] else ""
                name = str(expert['name'])[:28] if expert['name'] else ""
                region = str(expert['region'])[:13] if expert['region'] else ""
                city = str(expert['city'])[:13] if expert['city'] else ""
                take_part = str(expert['take_part'])[:7] if expert['take_part'] is not None else "0"
                grnti = str(expert['grnti'])[:13] if expert['grnti'] else ""
                key_words = str(expert['key_words'])[:18] if expert['key_words'] else ""

                content += f"{i:<3} {kod:<8} {name:<30} {region:<15} {city:<15} {take_part:<8} {grnti:<15} {key_words:<20}\n"

            # Сохраняем файл
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении файла: {str(e)}")

    def load_experts_with_filter(self, filter_sql="", bind_values=[], expert_codes=[]):
        model = QSqlQueryModel()
        sql = "SELECT * FROM Experts"
        if filter_sql:
            sql += " WHERE " + filter_sql

        query = QSqlQuery()
        query.prepare(sql)
        for value in bind_values:
            query.addBindValue(value)

        query.exec()
        model.setQuery(query)

        for i in range(model.columnCount()):
            field_name = model.record().fieldName(i)
            if field_name in FIELD_TRANSLATIONS:
                model.setHeaderData(i, Qt.Orientation.Horizontal, FIELD_TRANSLATIONS[field_name])
            else:
                model.setHeaderData(i, Qt.Orientation.Horizontal, field_name)

        self.tableView.setModel(model)
        self.tableView.setSortingEnabled(True)

        # Автоматическое подстраивание ширины столбцов
        self.adjust_table_columns()

        self.active_filter = (filter_sql, bind_values)
        self.filtered_expert_codes = expert_codes
        self.update_buttons_visibility()  # Обновляем видимость кнопок
        return model

    def on_add_click(self):
        if self.current_table == "Experts":
            self.add_expert()
        else:
            QMessageBox.information(self, "Информация", "Добавление недоступно для этой таблицы")

    def on_edit_click(self):
        if self.current_table == "Experts":
            self.edit_expert()
        elif self.current_table.startswith("group_"):
            self.edit_group_expert()
        else:
            QMessageBox.information(self, "Информация", "Редактирование недоступно для этой таблицы")

    def on_delete_click(self):
        if self.current_table == "Experts":
            self.delete_expert()
        elif self.current_table.startswith("group_"):
            self.delete_group_expert()
        else:
            QMessageBox.information(self, "Информация", "Удаление недоступно для этой таблицы")


    def on_table_double_clicked(self, index):
        """Открывает карточку эксперта по двойному клику по строке (Experts и group_*)"""
        if not index.isValid():
            return

        # Карточка нужна только для экспертов (в основной таблице и в таблице группы)
        if not (self.current_table == "Experts" or self.current_table.startswith("group_")):
            return

        model = self.tableView.model()
        expert_kod = model.data(model.index(index.row(), 0))  # 0-й столбец = kod

        if expert_kod is None or str(expert_kod).strip() == "":
            return

        dlg = ExpertCardDialog(QSqlDatabase.database(), expert_kod, self)
        dlg.exec()

    def add_expert(self):
        dlg = AddExpertDialog(QSqlDatabase.database(), self)
        if dlg.exec():
            self.load_table("Experts")

    def edit_expert(self):
        model = self.tableView.model()
        selection = self.tableView.selectionModel().selectedRows()
        if not selection:
            QMessageBox.warning(self, "Редактирование", "Выберите эксперта для редактирования.")
            return

        index = selection[0]
        expert_kod = model.data(model.index(index.row(), 0))
        dlg = EditExpertDialog(QSqlDatabase.database(), expert_kod, self)
        if dlg.exec():
            self.load_table("Experts")

    def edit_group_expert(self):
        """Редактирование эксперта в групповой таблице"""
        model = self.tableView.model()
        selection = self.tableView.selectionModel().selectedRows()
        if not selection:
            QMessageBox.warning(self, "Редактирование", "Выберите эксперта для редактирования.")
            return

        index = selection[0]
        expert_kod = model.data(model.index(index.row(), 0))
        dlg = EditExpertDialog(QSqlDatabase.database(), expert_kod, self)
        if dlg.exec():
            # Обновляем таблицу после редактирования
            if self.current_group_id and self.current_group_name:
                self.show_group_experts_table(self.current_group_id, self.current_group_name)

    def delete_expert(self):
        model = self.tableView.model()
        selection = self.tableView.selectionModel().selectedRows()
        if not selection:
            QMessageBox.warning(self, "Удаление", "Выберите эксперта для удаления.")
            return
        index = selection[0]
        id_value = model.data(model.index(index.row(), 0))

        # Создаем кастомный MessageBox с русскими кнопками
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Удаление")
        msg_box.setText(f"Удалить эксперта с ID {id_value}?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        # Создаем кастомные кнопки
        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

        # Устанавливаем кнопку по умолчанию
        msg_box.setDefaultButton(btn_no)

        # Показываем диалог
        msg_box.exec()

        # Проверяем какая кнопка была нажата
        if msg_box.clickedButton() == btn_yes:
            model.removeRow(index.row())
            model.submitAll()
            model.select()

    def delete_group_expert(self):
        """Удаление эксперта из группы с вычитанием единицы из столбца 'Участие'"""
        model = self.tableView.model()
        selection = self.tableView.selectionModel().selectedRows()
        if not selection:
            QMessageBox.warning(self, "Удаление", "Выберите эксперта для удаления из группы.")
            return

        index = selection[0]
        expert_kod = model.data(model.index(index.row(), 0))
        expert_name = model.data(model.index(index.row(), 1))
        current_take_part = model.data(model.index(index.row(), 6))  # Столбец "Участие"

        # Создаем кастомный MessageBox с русскими кнопками
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Удаление из группы")
        msg_box.setText(f"Удалить эксперта '{expert_name}' из группы?\n\n"
                        f"При этом счетчик 'Участие' будет уменьшен на 1.\n"
                        f"Текущее значение: {current_take_part if current_take_part is not None else 0}")
        msg_box.setIcon(QMessageBox.Icon.Question)

        # Создаем кастомные кнопки
        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

        # Устанавливаем кнопку по умолчанию
        msg_box.setDefaultButton(btn_no)

        # Показываем диалог
        msg_box.exec()

        if msg_box.clickedButton() == btn_yes:
            if self.current_group_id and self.current_group_name:
                try:
                    # Сначала уменьшаем счетчик участия
                    update_query = QSqlQuery()
                    update_query.prepare("""
                        UPDATE Experts 
                        SET take_part = CASE 
                            WHEN COALESCE(take_part, 0) > 0 THEN COALESCE(take_part, 0) - 1 
                            ELSE 0 
                        END
                        WHERE kod = ?
                    """)
                    update_query.addBindValue(expert_kod)

                    if not update_query.exec():
                        QMessageBox.critical(self, "Ошибка",
                                             f"Ошибка обновления счетчика участия: {update_query.lastError().text()}")
                        return

                    # Затем удаляем связь эксперта с группой
                    delete_query = QSqlQuery()
                    delete_query.prepare("DELETE FROM GroupExperts WHERE group_id = ? AND expert_kod = ?")
                    delete_query.addBindValue(self.current_group_id)
                    delete_query.addBindValue(expert_kod)

                    if delete_query.exec():
                        # Обновляем таблицу
                        self.show_group_experts_table(self.current_group_id, self.current_group_name)
                    else:
                        QMessageBox.critical(self, "Ошибка", f"Ошибка удаления: {delete_query.lastError().text()}")

                except Exception as e:
                    QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении эксперта из группы: {str(e)}")

    def on_filter_experts(self):
        """Обработчик для кнопки 'Фильтр' (первое применение фильтра)"""
        dlg = FilterExpertsDialog(QSqlDatabase.database(), self, {})
        if dlg.exec():
            if dlg.filters_applied:
                filter_sql, bind_values = dlg.get_filter_sql()
                expert_codes = dlg.get_filtered_expert_codes()
                self.load_experts_with_filter(filter_sql, bind_values, expert_codes)
                # Сохраняем текущие фильтры для следующего открытия
                self.current_filters = dlg.get_current_filters()
                print("Сохранены фильтры:", self.current_filters)

    def on_change_filter(self):
        """Обработчик для кнопки 'Изменить фильтр' (изменение существующего фильтра)"""
        dlg = FilterExpertsDialog(QSqlDatabase.database(), self, self.current_filters)
        if dlg.exec():
            if dlg.filters_applied:
                filter_sql, bind_values = dlg.get_filter_sql()
                expert_codes = dlg.get_filtered_expert_codes()
                self.load_experts_with_filter(filter_sql, bind_values, expert_codes)
                # Сохраняем текущие фильтры для следующего открытия
                self.current_filters = dlg.get_current_filters()
                print("Сохранены фильтры:", self.current_filters)

    def add_to_existing_group(self):
        """Добавляет отфильтрованных экспертов к существующей группе"""
        if not self.filtered_expert_codes:
            QMessageBox.warning(self, "Ошибка", "Нет отфильтрованных экспертов для добавления в группу")
            return

        # Получаем список существующих групп
        query = QSqlQuery()
        query.exec("SELECT id, name FROM ExpertGroups ORDER BY name")

        groups = []
        while query.next():
            group_id = query.value(0)
            group_name = query.value(1)
            groups.append((group_id, group_name))

        if not groups:
            QMessageBox.warning(self, "Ошибка", "Нет существующих групп. Сначала создайте группу.")
            return

        # Диалог выбора группы
        group_names = [f"{name} (ID: {id})" for id, name in groups]
        group_name, ok = QInputDialog.getItem(
            self,
            "Выбор группы",
            "Выберите группу для добавления экспертов:",
            group_names,
            0,  # текущий индекс
            False  # не редактируемый
        )

        if not ok or not group_name:
            return

        # Извлекаем ID группы из выбранного элемента
        selected_group_id = None
        for group_id, name in groups:
            if f"{name} (ID: {group_id})" == group_name:
                selected_group_id = group_id
                break

        if not selected_group_id:
            QMessageBox.critical(self, "Ошибка", "Не удалось определить выбранную группу")
            return

        # Подтверждение добавления
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Добавление к группе")
        msg_box.setText(f"Добавить {len(self.filtered_expert_codes)} экспертов в группу '{group_name}'?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

        msg_box.setDefaultButton(btn_yes)
        msg_box.exec()

        if msg_box.clickedButton() != btn_yes:
            return

        # Добавляем экспертов в группу
        success_count = 0
        duplicate_count = 0

        for expert_code in self.filtered_expert_codes:
            # Проверяем, не добавлен ли уже эксперт в эту группу
            check_query = QSqlQuery()
            check_query.prepare("SELECT 1 FROM GroupExperts WHERE group_id = ? AND expert_kod = ?")
            check_query.addBindValue(selected_group_id)
            check_query.addBindValue(expert_code)

            if check_query.exec() and check_query.next():
                duplicate_count += 1
                continue

            # Добавляем эксперта в группу
            insert_query = QSqlQuery()
            insert_query.prepare("INSERT INTO GroupExperts (group_id, expert_kod) VALUES (?, ?)")
            insert_query.addBindValue(selected_group_id)
            insert_query.addBindValue(expert_code)

            if insert_query.exec():
                success_count += 1

        # Обновляем список групп, если мы сейчас в режиме просмотра групп
        self.group_list_widget.load_groups()

    def create_group_from_filter(self):
        if not self.filtered_expert_codes:
            QMessageBox.warning(self, "Ошибка", "Нет отфильтрованных экспертов для создания группы")
            return

        group_name, ok = QInputDialog.getText(
            self,
            "Создание группы экспертов",
            "Введите название группы:",
            text=""
        )

        if not ok:
            return

        if not group_name.strip():
            QMessageBox.warning(self, "Ошибка", "Введите название группы")
            return

        # Создаем кастомный MessageBox с русскими кнопки для подтверждения создания группы
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Создание группы")
        msg_box.setText(f"Создать группу '{group_name}' из {len(self.filtered_expert_codes)} экспертов?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        # Создаем кастомные кнопки
        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

        # Устанавливаем кнопку по умолчанию
        msg_box.setDefaultButton(btn_yes)

        # Показываем диалог
        msg_box.exec()

        # Проверяем какая кнопка была нажата
        if msg_box.clickedButton() != btn_yes:
            return

        try:
            query = QSqlQuery()

            # Создаем группу
            query.prepare("INSERT INTO ExpertGroups (name, created_at) VALUES (?, datetime('now'))")
            query.addBindValue(group_name.strip())

            if not query.exec():
                QMessageBox.critical(self, "Ошибка", f"Ошибка создания группы: {query.lastError().text()}")
                return

            group_id = query.lastInsertId()

            # Добавляем экспертов в группу
            success_count = 0
            for expert_code in self.filtered_expert_codes:
                query.prepare("INSERT INTO GroupExperts (group_id, expert_kod) VALUES (?, ?)")
                query.addBindValue(group_id)
                query.addBindValue(expert_code)
                if query.exec():
                    success_count += 1

            # Очищаем фильтр после создания группы
            self.clear_filter()

            # Обновляем список групп
            self.group_list_widget.load_groups()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка создания группы: {str(e)}")

    def clear_filter(self):
        # Создаем кастомный MessageBox с русскими кнопками для подтверждения отмены фильтра
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Отменить фильтр")
        msg_box.setText("Отменить текущий фильтр и показать всех экспертов?")
        msg_box.setIcon(QMessageBox.Icon.Question)

        # Создаем кастомные кнопки
        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

        # Устанавливаем кнопку по умолчанию
        msg_box.setDefaultButton(btn_yes)

        # Показываем диалог
        msg_box.exec()

        # Проверяем какая кнопка была нажата
        if msg_box.clickedButton() == btn_yes:
            self.active_filter = None
            self.filtered_expert_codes = []
            self.current_filters = {}
            self.load_table("Experts")
            self.update_buttons_visibility()


window = MainWindow()
window.show()
app.exec()
