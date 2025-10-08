# main.py
# Uygulama giriş noktası (qdarkstyle ile tema uygula)

import sys
import os
from PySide6.QtWidgets import QApplication
from qdarkstyle import load_stylesheet  # DÜZELTİLDİ: apply_stylesheet -> load_stylesheet
from login_dialog import LoginDialog
from main_window import MainWindow
from utils import ensure_directories
from config_manager import ConfigManager
from constants import app, current_user

def login_popup():
    login = LoginDialog()
    if login.exec() == LoginDialog.Accepted:
        window = MainWindow()
        window.show()
        MainWindow.instance = window

def main():
    ensure_directories()
    app = QApplication(sys.argv)
    stylesheet = load_stylesheet(qt_api='pyside6')  # DÜZELTİLDİ
    app.setStyleSheet(stylesheet)
    app.setStyle('Fusion')
    
    config_manager = ConfigManager()
    
    if config_manager.load_session():
        window = MainWindow()
        window.show()
        MainWindow.instance = window
    else:
        login_popup()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()