# register_dialog.py
# Kayıt ekranı

from PySide6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox
from PySide6.QtCore import Qt
from datetime import datetime
from config_manager import ConfigManager
from logger import Logger
from thread_manager import ThreadManager
from constants import THEMES, LANGUAGES

class RegisterDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.thread_manager = ThreadManager()
        self.lang = self.config_manager.get_language()
        self.setWindowTitle(self.lang['register'])
        self.setFixedSize(400, 400)
        self.center()
        self.init_ui()

    def center(self):
        frame = self.frameGeometry()
        screen = self.screen().geometry()
        frame.moveCenter(screen.center())
        self.move(frame.topLeft())

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        title_label = QLabel(self.lang['register'])
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title_label)

        form_layout = QFormLayout()
        self.username_entry = QLineEdit()
        self.username_entry.setPlaceholderText(self.lang['username'])
        form_layout.addRow(self.lang['username'] + ":", self.username_entry)

        self.display_name_entry = QLineEdit()
        self.display_name_entry.setPlaceholderText("Display Name")
        form_layout.addRow("Display Name:", self.display_name_entry)

        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.Password)
        self.password_entry.setPlaceholderText(self.lang['password'])
        form_layout.addRow(self.lang['password'] + ":", self.password_entry)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES.keys()))
        form_layout.addRow("Theme:", self.theme_combo)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.try_register)
        button_layout.addWidget(save_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

    def try_register(self):
        from utils import hash_password
        username = self.username_entry.text().strip()
        display_name = self.display_name_entry.text().strip() or username
        password = self.password_entry.text()
        theme = self.theme_combo.currentText()

        if not all([username, password]):
            self.thread_manager.show_notification(self.lang['error'], "All fields required!", 5000)
            return

        if len(password) < 4:
            self.thread_manager.show_notification(self.lang['error'], "Password must be at least 4 characters!", 5000)
            return

        users = self.config_manager.load_users()
        if username in users:
            self.thread_manager.show_notification(self.lang['error'], "Username already exists!", 5000)
            return

        password_hash = hash_password(password)
        users[username] = {
            "password": password_hash,
            "salt": "default_salt",
            "is_admin": False,
            "created_date": datetime.now().isoformat(),
            "last_login": None,
            "login_count": 0,
            "theme": theme,
            "display_name": display_name
        }
        self.config_manager.save_users(users)
        self.logger.log(f"New user registered: {username}")
        self.logger.log_changelog(f"New user registered: {username}")
        self.thread_manager.show_notification(self.lang['success'], "Account created!", 5000)
        self.accept()

    def closeEvent(self, event):
        self.thread_manager.cleanup()
        event.accept()