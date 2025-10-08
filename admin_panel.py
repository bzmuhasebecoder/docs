# admin_panel.py
# Admin paneli ve changelog için syntax highlighting

import os
import platform
import shutil
from datetime import datetime
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QTabWidget, QWidget, QTextEdit, QFileDialog, QMessageBox, QLabel
from PySide6.QtCore import Qt, QRegularExpression
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor
from config_manager import ConfigManager
from logger import Logger
from thread_manager import ThreadManager
from register_dialog import RegisterDialog
from constants import SCRIPTS_DIR, LOGO_FILE, CHANGELOG_FILE, current_user, THEMES, current_theme, LANGUAGES

class ChangelogHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        theme = THEMES.get(current_theme, THEMES["dark"])
        self.highlighting_rules = []

        timestamp_format = QTextCharFormat()
        timestamp_format.setForeground(QColor(theme.get('accent', '#569cd6')))
        self.highlighting_rules.append((QRegularExpression(r"\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]"), timestamp_format))

        user_format = QTextCharFormat()
        user_format.setForeground(QColor('#4ec9b0'))
        self.highlighting_rules.append((QRegularExpression(r"\b\w+\b(?= -| user)"), user_format))

        action_format = QTextCharFormat()
        action_format.setForeground(QColor('#ce9178'))
        self.highlighting_rules.append((QRegularExpression(r"(added|deleted|run|updated|admin|revoked)"), action_format))

    def highlightBlock(self, text):
        for pattern, format_ in self.highlighting_rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format_)

class AdminPanel(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.thread_manager = ThreadManager()
        self.lang = self.config_manager.get_language()
        self.setWindowTitle("Admin Panel")
        self.setFixedSize(1000, 700)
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

        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)

        users_tab = QWidget()
        users_layout = QVBoxLayout()
        users_tab.setLayout(users_layout)

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(6)
        self.user_table.setHorizontalHeaderLabels(["Username", "Display Name", "Role", "Logins", "Last Login", "Created"])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        users_layout.addWidget(self.user_table)

        button_layout = QHBoxLayout()
        add_btn = QPushButton("Add User")
        add_btn.clicked.connect(self.add_user)
        button_layout.addWidget(add_btn)

        promote_btn = QPushButton("Promote/Demote")
        promote_btn.clicked.connect(self.promote_user)
        button_layout.addWidget(promote_btn)

        delete_btn = QPushButton("Delete User")
        delete_btn.clicked.connect(self.delete_user)
        button_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_users)
        button_layout.addWidget(refresh_btn)

        users_layout.addLayout(button_layout)
        tab_widget.addTab(users_tab, "Users")

        system_tab = QWidget()
        system_layout = QVBoxLayout()
        system_tab.setLayout(system_layout)

        system_info = QLabel(f"Platform: {platform.system()}\nPython Version: {platform.python_version()}\nScripts: {len(os.listdir(SCRIPTS_DIR)) if os.path.exists(SCRIPTS_DIR) else 0}")
        system_layout.addWidget(system_info)

        load_logo_btn = QPushButton("Load Logo")
        load_logo_btn.clicked.connect(self.load_logo)
        system_layout.addWidget(load_logo_btn)

        tab_widget.addTab(system_tab, "System")

        changelog_tab = QWidget()
        changelog_layout = QVBoxLayout()
        changelog_tab.setLayout(changelog_layout)

        self.changelog_text = QTextEdit()
        self.changelog_highlighter = ChangelogHighlighter(self.changelog_text.document())
        with open(CHANGELOG_FILE, 'r', encoding='utf-8') as f:
            self.changelog_text.setText(f.read())
        changelog_layout.addWidget(self.changelog_text)

        tab_widget.addTab(changelog_tab, "Changelog")

        self.refresh_users()

    def refresh_users(self):
        users = self.config_manager.load_users()
        self.user_table.setRowCount(len(users))
        row = 0
        for username, user_data in users.items():
            self.user_table.setItem(row, 0, QTableWidgetItem(username))
            self.user_table.setItem(row, 1, QTableWidgetItem(user_data.get('display_name', username)))
            role = "Admin" if user_data.get('is_admin', False) else "User"
            self.user_table.setItem(row, 2, QTableWidgetItem(role))
            self.user_table.setItem(row, 3, QTableWidgetItem(str(user_data.get('login_count', 0))))
            last_login = user_data.get('last_login', 'Never')
            if last_login != 'Never':
                last_login = datetime.fromisoformat(last_login).strftime("%d.%m.%Y %H:%M")
            self.user_table.setItem(row, 4, QTableWidgetItem(last_login))
            created_date = datetime.fromisoformat(user_data.get('created_date', 'Unknown')).strftime("%d.%m.%Y %H:%M")
            self.user_table.setItem(row, 5, QTableWidgetItem(created_date))
            row += 1

    def add_user(self):
        register_dialog = RegisterDialog(self)
        if register_dialog.exec() == QDialog.Accepted:
            self.refresh_users()
            self.logger.log_changelog("New user added")

    def promote_user(self):
        row = self.user_table.currentRow()
        if row < 0:
            self.thread_manager.show_notification("Warning", "Select a user!", 5000)
            return
        username = self.user_table.item(row, 0).text()
        if username == current_user:
            self.thread_manager.show_notification("Warning", "Cannot change your own role!", 5000)
            return
        users = self.config_manager.load_users()
        if username in users:
            users[username]['is_admin'] = not users[username].get('is_admin', False)
            self.config_manager.save_users(users)
            self.refresh_users()
            action = "promoted to admin" if users[username]['is_admin'] else "revoked admin"
            self.thread_manager.show_notification("Success", f"{username} {action}!", 5000)
            self.logger.log_changelog(f"User role changed: {username} - {action}")

    def delete_user(self):
        row = self.user_table.currentRow()
        if row < 0:
            self.thread_manager.show_notification("Warning", "Select a user!", 5000)
            return
        username = self.user_table.item(row, 0).text()
        if username == current_user or username == "admin":
            self.thread_manager.show_notification("Warning", "Cannot delete self or admin!", 5000)
            return
        reply = QMessageBox.question(self, "Confirm", f"Delete {username}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            users = self.config_manager.load_users()
            del users[username]
            self.config_manager.save_users(users)
            self.refresh_users()
            self.thread_manager.show_notification("Success", f"{username} deleted!", 5000)
            self.logger.log_changelog(f"User deleted: {username}")

    def load_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Logo", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            shutil.copy2(file_path, LOGO_FILE)
            self.thread_manager.show_notification("Success", "Logo updated!", 5000)
            self.logger.log_changelog("Logo updated")

    def closeEvent(self, event):
        self.thread_manager.cleanup()
        event.accept()