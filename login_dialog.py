# login_dialog.py
# Giriş ekranı - Basit ve Modern

import os
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QCheckBox, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from datetime import datetime
from config_manager import ConfigManager
from logger import Logger
from thread_manager import ThreadManager
from register_dialog import RegisterDialog
from constants import current_user, current_theme, LANGUAGES, LOGIN_LOGO_FILE
from utils import verify_password, ensure_directories

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.thread_manager = ThreadManager()
        self.lang = self.config_manager.get_language()
        self.setWindowTitle("🚀 Wicenta BZ - Login")
        self.setFixedSize(420, 580)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        self.center()
        self.init_ui()

    def center(self):
        frame = self.frameGeometry()
        screen = self.screen().geometry()
        frame.moveCenter(screen.center())
        self.move(frame.topLeft())

    def init_ui(self):
        # Gradient arka plan için stylesheet
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e2e;
            }
            QLabel {
                color: #ecf0f1;
            }
            QLineEdit {
                background-color: #2d2d44;
                color: #ecf0f1;
                border: 2px solid #4a90e2;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #667eea;
            }
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
            QPushButton#loginBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QPushButton#loginBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #5568d3, stop:1 #6a3f8f);
            }
            QCheckBox {
                color: #ecf0f1;
                font-size: 13px;
            }
        """)
        
        # Ana layout
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # LOGO VE BAŞLIK
        logo_label = QLabel("🚀")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("font-size: 70px; padding: 10px; background: transparent;")
        layout.addWidget(logo_label)

        title_label = QLabel("WICENTA BZ")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 32px; font-weight: bold; margin-bottom: 5px; color: #667eea;")
        layout.addWidget(title_label)

        subtitle_label = QLabel("Script Yönetim Sistemi")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet("font-size: 14px; margin-bottom: 30px; color: #95a5a6;")
        layout.addWidget(subtitle_label)

        # FORM
        username_label = QLabel("👤 Kullanıcı Adı")
        username_label.setStyleSheet("font-weight: 600; font-size: 13px;")
        layout.addWidget(username_label)
        
        self.username_entry = QLineEdit()
        self.username_entry.setPlaceholderText("Kullanıcı adınızı giriniz")
        self.username_entry.setMinimumHeight(45)
        layout.addWidget(self.username_entry)

        password_label = QLabel("🔒 Şifre")
        password_label.setStyleSheet("font-weight: 600; font-size: 13px; margin-top: 10px;")
        layout.addWidget(password_label)
        
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.Password)
        self.password_entry.setPlaceholderText("Şifrenizi giriniz")
        self.password_entry.returnPressed.connect(self.try_login)
        self.password_entry.setMinimumHeight(45)
        layout.addWidget(self.password_entry)

        self.remember_cb = QCheckBox("💾 Beni Hatırla")
        self.remember_cb.setStyleSheet("margin-top: 10px; font-size: 13px;")
        layout.addWidget(self.remember_cb)

        # BUTONLAR
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        login_btn = QPushButton("🚀 Giriş Yap")
        login_btn.setObjectName("loginBtn")
        login_btn.clicked.connect(self.try_login)
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.setMinimumHeight(50)
        button_layout.addWidget(login_btn)

        register_btn = QPushButton("📝 Kayıt Ol")
        register_btn.clicked.connect(self.show_register)
        register_btn.setCursor(Qt.PointingHandCursor)
        register_btn.setMinimumHeight(50)
        button_layout.addWidget(register_btn)

        layout.addLayout(button_layout)

        # DEMO
        demo_label = QLabel("🔑 Demo Giriş: <b>admin</b> / <b>6134</b>")
        demo_label.setAlignment(Qt.AlignCenter)
        demo_label.setStyleSheet("font-size: 13px; margin-top: 20px; padding: 12px; background-color: #2d2d44; border-radius: 6px; color: #f39c12;")
        layout.addWidget(demo_label)

        # Focus
        self.username_entry.setFocus()

    def try_login(self):
        global current_user, current_theme
        username = self.username_entry.text().strip()
        password = self.password_entry.text()

        if not username:
            self.thread_manager.show_notification(self.lang['error'], "Kullanıcı adı gerekli!", 5000)
            self.username_entry.setFocus()
            return

        if not password:
            self.thread_manager.show_notification(self.lang['error'], "Şifre gerekli!", 5000)
            self.password_entry.setFocus()
            return

        users = self.config_manager.load_users()
        if username in users:
            user_data = users[username]
            
            # Şifre kontrolü (eski ve yeni hash yöntemleri için uyumluluk)
            if 'salt' in user_data:
                # Yeni hash yöntemi
                is_valid = verify_password(password, user_data['password'], user_data['salt'])
            else:
                # Eski hash yöntemi (geriye dönük uyumluluk)
                from utils import hash_password
                input_hash, _ = hash_password(password)
                is_valid = input_hash == user_data['password']
            
            if is_valid:
                current_user = username
                current_theme = user_data.get('theme', 'dark')
                
                # Kullanıcı istatistiklerini güncelle
                users[username]['last_login'] = datetime.now().isoformat()
                users[username]['login_count'] = users[username].get('login_count', 0) + 1
                self.config_manager.save_users(users)
                
                # Remember me
                if self.remember_cb.isChecked():
                    self.config_manager.save_session(username)
                else:
                    self.config_manager.clear_session()
                
                self.logger.log(f"Kullanıcı giriş yaptı: {username}")
                self.logger.log_changelog(f"Kullanıcı giriş yaptı: {username}")
                self.thread_manager.show_notification(
                    self.lang['success'], 
                    f"{self.lang['welcome']}, {user_data.get('display_name', username)}!", 
                    3000
                )
                self.accept()
            else:
                self.thread_manager.show_notification(self.lang['error'], "Geçersiz şifre!", 5000)
                self.password_entry.clear()
                self.password_entry.setFocus()
        else:
            self.thread_manager.show_notification(self.lang['error'], "Kullanıcı bulunamadı!", 5000)
            self.username_entry.clear()
            self.password_entry.clear()
            self.username_entry.setFocus()

    def show_register(self):
        register_dialog = RegisterDialog(self)
        if register_dialog.exec() == QDialog.Accepted:
            self.thread_manager.show_notification(
                self.lang['success'], 
                "Kayıt başarılı! Şimdi giriş yapabilirsiniz.", 
                5000
            )
            self.username_entry.setText(register_dialog.username_entry.text())
            self.password_entry.clear()
            self.password_entry.setFocus()

    def closeEvent(self, event):
        self.thread_manager.cleanup()
        event.accept()