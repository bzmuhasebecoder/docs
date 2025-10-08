# main_window.py
# Ana uygulama penceresi (qdarkstyle ile stil, gradient renkler)

import os
import shutil
import threading
import subprocess
import zipfile
from datetime import datetime
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QTextEdit, QFrame, QSplitter, QFileDialog,
    QMessageBox, QInputDialog
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QPixmap
from config_manager import ConfigManager
from logger import Logger
from thread_manager import ThreadManager
from admin_panel import AdminPanel
from settings_dialog import SettingsDialog
from constants import SCRIPTS_DIR, LOGO_FILE, TEMPLATES_DIR, BACKUP_DIR, LOG_FILE, current_user, app, THEMES, current_theme, LANGUAGES

class MainWindow(QMainWindow):
    instance = None

    def __init__(self):
        super().__init__()
        MainWindow.instance = self
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.thread_manager = ThreadManager()
        self.lang = self.config_manager.get_language()
        self.setWindowTitle("🚀 Wicenta BZ Project - Script Manager")
        self.resize(1500, 850)
        self.setMinimumSize(1200, 700)
        self.center()
        self.apply_theme()
        self.init_ui()
        self.load_logs()
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)

    def apply_theme(self):
        # Modern gradient tema
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            QFrame#header {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 10px;
            }
            QFrame#infoBar {
                background-color: #2d2d44;
                border-radius: 8px;
            }
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
            QPushButton#adminBtn {
                background-color: #f39c12;
                color: #1e1e2e;
            }
            QPushButton#adminBtn:hover {
                background-color: #e67e22;
            }
            QPushButton#logoutBtn {
                background-color: #e74c3c;
            }
            QPushButton#logoutBtn:hover {
                background-color: #c0392b;
            }
            QLabel {
                color: #ecf0f1;
            }
            QLineEdit {
                background-color: #2d2d44;
                color: #ecf0f1;
                border: 2px solid #4a90e2;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #667eea;
            }
            QListWidget {
                background-color: #2d2d44;
                color: #ecf0f1;
                border: 2px solid #4a90e2;
                border-radius: 6px;
                padding: 5px;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QListWidget::item:hover {
                background-color: #3d3d5c;
            }
            QTextEdit {
                background-color: #2d2d44;
                color: #ecf0f1;
                border: 2px solid #4a90e2;
                border-radius: 6px;
                padding: 10px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
            }
        """)

    def center(self):
        frame = self.frameGeometry()
        screen = self.screen().geometry()
        frame.moveCenter(screen.center())
        self.move(frame.topLeft())

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Header - Gradient ve modern
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout()
        header.setLayout(header_layout)
        header.setFixedHeight(60)
        header.setContentsMargins(15, 10, 15, 10)

        # Sol: Logo ve Başlık
        logo_label = QLabel("🚀 WICENTA BZ")
        logo_label.setStyleSheet("font-size: 18px; font-weight: bold; color: white; background: transparent;")
        header_layout.addWidget(logo_label)

        # Kullanıcı bilgisi
        users = self.config_manager.load_users()
        display_name = users.get(current_user, {}).get('display_name', current_user or "Guest")
        user_info = QLabel(f"👤 {display_name}")
        user_info.setStyleSheet("font-size: 13px; color: white; background: transparent; padding: 0 15px;")
        header_layout.addWidget(user_info)
        
        header_layout.addStretch()

        # Saat ve Tarih
        self.clock_label = QLabel(datetime.now().strftime("%H:%M:%S"))
        self.clock_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white; background: transparent; padding: 0 10px;")
        header_layout.addWidget(self.clock_label)

        self.date_label = QLabel(datetime.now().strftime("%d.%m.%Y"))
        self.date_label.setStyleSheet("font-size: 12px; color: rgba(255,255,255,0.9); background: transparent; padding: 0 10px;")
        header_layout.addWidget(self.date_label)

        # Sağ: Butonlar - küçük ve kompakt
        if users.get(current_user, {}).get('is_admin', False):
            admin_btn = QPushButton("👑")
            admin_btn.setObjectName("adminBtn")
            admin_btn.setToolTip("Admin Panel")
            admin_btn.clicked.connect(self.show_admin_panel)
            admin_btn.setCursor(Qt.PointingHandCursor)
            admin_btn.setFixedSize(40, 40)
            header_layout.addWidget(admin_btn)

        settings_btn = QPushButton("⚙️")
        settings_btn.setToolTip("Ayarlar")
        settings_btn.clicked.connect(self.show_settings)
        settings_btn.setCursor(Qt.PointingHandCursor)
        settings_btn.setFixedSize(40, 40)
        header_layout.addWidget(settings_btn)

        help_btn = QPushButton("❓")
        help_btn.setToolTip("Yardım")
        help_btn.clicked.connect(self.show_help)
        help_btn.setCursor(Qt.PointingHandCursor)
        help_btn.setFixedSize(40, 40)
        header_layout.addWidget(help_btn)

        logout_btn = QPushButton("🚪")
        logout_btn.setObjectName("logoutBtn")
        logout_btn.setToolTip("Çıkış")
        logout_btn.clicked.connect(self.logout)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setFixedSize(40, 40)
        header_layout.addWidget(logout_btn)

        main_layout.addWidget(header)

        # Info Bar
        details_frame = QFrame()
        details_frame.setObjectName("infoBar")
        details_layout = QHBoxLayout()
        details_layout.setSpacing(30)
        details_frame.setLayout(details_layout)
        details_frame.setFixedHeight(60)
        details_frame.setContentsMargins(20, 10, 20, 10)

        script_count = len([f for f in os.listdir(SCRIPTS_DIR) if f.endswith('.py')]) if os.path.exists(SCRIPTS_DIR) else 0
        login_count = users.get(current_user, {}).get('login_count', 0)
        last_login = users.get(current_user, {}).get('last_login', 'Not Available')
        if last_login != 'Not Available':
            try:
                last_login = datetime.fromisoformat(last_login).strftime("%d.%m.%Y %H:%M")
            except:
                last_login = 'N/A'
        
        # Info kartları
        account_label = QLabel(f"👤 Hesap: <b>{display_name}</b>")
        account_label.setStyleSheet("font-size: 14px; padding: 5px;")
        details_layout.addWidget(account_label)
        
        scripts_label = QLabel(f"📜 Scriptler: <b>{script_count}</b>")
        scripts_label.setStyleSheet("font-size: 14px; padding: 5px;")
        details_layout.addWidget(scripts_label)
        
        logins_label = QLabel(f"🔐 Giriş Sayısı: <b>{login_count}</b>")
        logins_label.setStyleSheet("font-size: 14px; padding: 5px;")
        details_layout.addWidget(logins_label)
        
        lastlogin_label = QLabel(f"🕐 Son Giriş: <b>{last_login}</b>")
        lastlogin_label.setStyleSheet("font-size: 14px; padding: 5px;")
        details_layout.addWidget(lastlogin_label)
        
        details_layout.addStretch()
        
        main_layout.addWidget(details_frame)

        # Ana İçerik
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # Sol Panel - Script Library
        left_panel = QFrame()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        left_panel.setLayout(left_layout)
        left_panel.setFixedWidth(320)
        left_panel.setContentsMargins(10, 10, 10, 10)

        panel_title = QLabel("📂 Script Kütüphanesi")
        panel_title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 8px; color: #667eea;")
        left_layout.addWidget(panel_title)

        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("🔍 Script ara...")
        self.search_entry.textChanged.connect(self.search_scripts)
        left_layout.addWidget(self.search_entry)

        self.script_list = QListWidget()
        self.script_list.itemClicked.connect(self.preview_script)
        left_layout.addWidget(self.script_list)
        splitter.addWidget(left_panel)

        # Orta Panel - Preview
        middle_panel = QFrame()
        middle_layout = QVBoxLayout()
        middle_layout.setSpacing(10)
        middle_panel.setLayout(middle_layout)
        middle_panel.setContentsMargins(10, 10, 10, 10)
        
        preview_title = QLabel("📝 Script Önizleme")
        preview_title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 8px; color: #667eea;")
        middle_layout.addWidget(preview_title)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText("Önizlemek için bir script seçin...")
        middle_layout.addWidget(self.preview_text)
        splitter.addWidget(middle_panel)

        # Sağ Panel - Activity Log
        right_panel = QFrame()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(10)
        right_panel.setLayout(right_layout)
        right_panel.setContentsMargins(10, 10, 10, 10)
        
        log_title = QLabel("📊 Aktivite Logu")
        log_title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 8px; color: #667eea;")
        right_layout.addWidget(log_title)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setPlaceholderText("Aktivite logları burada görünecek...")
        right_layout.addWidget(self.log_text)
        splitter.addWidget(right_panel)

        splitter.setSizes([300, 600, 400])

        # Alt Butonlar
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setContentsMargins(10, 10, 10, 10)
        
        add_btn = QPushButton("➕ Script Ekle")
        add_btn.clicked.connect(self.add_script)
        add_btn.setMinimumHeight(45)
        add_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(add_btn)
        
        run_btn = QPushButton("▶️ Çalıştır")
        run_btn.clicked.connect(self.run_script)
        run_btn.setMinimumHeight(45)
        run_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(run_btn)
        
        delete_btn = QPushButton("🗑️ Sil")
        delete_btn.clicked.connect(self.delete_script)
        delete_btn.setMinimumHeight(45)
        delete_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(delete_btn)
        
        template_btn = QPushButton("📜 Şablon Oluştur")
        template_btn.clicked.connect(self.create_template)
        template_btn.setMinimumHeight(45)
        template_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(template_btn)
        
        backup_btn = QPushButton("💾 Yedekle")
        backup_btn.clicked.connect(self.backup_scripts)
        backup_btn.setMinimumHeight(45)
        backup_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(backup_btn)
        
        export_btn = QPushButton("📤 Export")
        export_btn.clicked.connect(self.export_scripts)
        export_btn.setMinimumHeight(45)
        export_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(export_btn)
        
        clear_btn = QPushButton("🧹 Log Temizle")
        clear_btn.clicked.connect(self.clear_log)
        clear_btn.setMinimumHeight(45)
        clear_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(clear_btn)
        
        main_layout.addLayout(button_layout)

        self.load_scripts()

    def update_clock(self):
        self.clock_label.setText(datetime.now().strftime("%H:%M:%S"))
        self.date_label.setText(datetime.now().strftime("%d.%m.%Y"))

    def load_scripts(self):
        self.script_list.clear()
        if os.path.exists(SCRIPTS_DIR):
            for file in os.listdir(SCRIPTS_DIR):
                if file.endswith('.py'):
                    self.script_list.addItem(file)

    def search_scripts(self):
        query = self.search_entry.text().lower()
        self.script_list.clear()
        if os.path.exists(SCRIPTS_DIR):
            for file in os.listdir(SCRIPTS_DIR):
                if file.endswith('.py') and query in file.lower():
                    self.script_list.addItem(file)

    def preview_script(self, item):
        script_path = os.path.join(SCRIPTS_DIR, item.text())
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                self.preview_text.setText(f.read())
        except Exception as e:
            self.preview_text.setText(f"Error: {str(e)}")

    def add_script(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Script", "", "Python Files (*.py)")
        if file_path:
            dest_path = os.path.join(SCRIPTS_DIR, os.path.basename(file_path))
            shutil.copy2(file_path, dest_path)
            self.load_scripts()
            self.thread_manager.show_notification(self.lang['success'], "Script added!", 5000)
            self.logger.log(f"Script added: {os.path.basename(file_path)}")
            self.logger.log_changelog(f"Script added: {os.path.basename(file_path)}")
            self.load_logs()

    def run_script(self):
        current_item = self.script_list.currentItem()
        if not current_item:
            self.thread_manager.show_notification(self.lang['warning'], "Select a script!", 5000)
            return
        script_path = os.path.join(SCRIPTS_DIR, current_item.text())
        def run():
            try:
                result = subprocess.run(['python', script_path], capture_output=True, text=True)
                output = result.stdout + result.stderr
                self.logger.log(f"Script run: {current_item.text()}\nOutput:\n{output}")
                self.logger.log_changelog(f"Script run: {current_item.text()}")
                self.thread_manager.show_notification(self.lang['success'], f"{current_item.text()} run!", 5000)
                self.load_logs()
            except Exception as e:
                self.logger.log(f"Script error: {current_item.text()}\nError: {str(e)}")
                self.thread_manager.show_notification(self.lang['error'], f"Script error: {str(e)}", 5000)
                self.load_logs()
        thread = threading.Thread(target=run, daemon=True)
        self.thread_manager.active_threads.append(thread)
        thread.start()

    def delete_script(self):
        current_item = self.script_list.currentItem()
        if not current_item:
            self.thread_manager.show_notification(self.lang['warning'], "Select a script!", 5000)
            return
        script_name = current_item.text()  # Önce ismi kaydet
        reply = QMessageBox.question(self, "Confirm", f"Delete {script_name}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            script_path = os.path.join(SCRIPTS_DIR, script_name)
            os.remove(script_path)
            self.preview_text.clear()
            self.load_scripts()
            self.thread_manager.show_notification(self.lang['success'], "Script deleted!", 5000)
            self.logger.log(f"Script deleted: {script_name}")
            self.logger.log_changelog(f"Script deleted: {script_name}")
            self.load_logs()

    def create_template(self):
        template_name, ok = QInputDialog.getText(self, "Template", "Template name:")
        if ok and template_name:
            if not template_name.endswith('.py'):
                template_name += '.py'
            template_path = os.path.join(TEMPLATES_DIR, template_name)
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write("# Simple template\nprint('Hello!')")
            shutil.copy2(template_path, os.path.join(SCRIPTS_DIR, template_name))
            self.load_scripts()
            self.thread_manager.show_notification(self.lang['success'], f"Template created: {template_name}", 5000)
            self.logger.log_changelog(f"Template created: {template_name}")
            self.load_logs()

    def backup_scripts(self):
        backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path = os.path.join(BACKUP_DIR, backup_name)
        if os.path.exists(SCRIPTS_DIR):
            shutil.copytree(SCRIPTS_DIR, backup_path)
            self.thread_manager.show_notification(self.lang['success'], f"Backup: {backup_name}", 5000)
            self.logger.log(f"Backup: {backup_name}")
            self.logger.log_changelog(f"Backup created: {backup_name}")
            self.load_logs()

    def export_scripts(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export", "", "ZIP (*.zip)")
        if file_path:
            with zipfile.ZipFile(file_path, 'w') as zf:
                for root, _, files in os.walk(SCRIPTS_DIR):
                    for file in files:
                        if file.endswith('.py'):
                            zf.write(os.path.join(root, file), file)
            self.thread_manager.show_notification(self.lang['success'], "Export completed!", 5000)
            self.logger.log_changelog(f"Scripts exported: {file_path}")
            self.load_logs()

    def clear_log(self):
        self.log_text.clear()
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write("")
        self.logger.log("Log cleared")
        self.logger.log_changelog("Log cleared")
        self.load_logs()

    def load_logs(self):
        try:
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                self.log_text.setText(f.read())
        except FileNotFoundError:
            self.log_text.setText("")

    def show_admin_panel(self):
        if not self.config_manager.load_users().get(current_user, {}).get('is_admin', False):
            self.thread_manager.show_notification(self.lang['error'], "Admin access only!", 5000)
            return
        admin = AdminPanel(self)
        admin.exec()

    def show_settings(self):
        settings = SettingsDialog(self)
        settings.exec()

    def show_help(self):
        self.thread_manager.show_notification("Help", "F1: Help\nF5: Refresh\nCtrl+Q: Exit", 5000)

    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Logout now?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.thread_manager.cleanup()
            self.close()
            from main import login_popup
            login_popup()

    def closeEvent(self, event):
        self.thread_manager.cleanup()
        event.accept()