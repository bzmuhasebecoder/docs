# notification_manager.py
# Gelişmiş bildirim sistemi

from PySide6.QtWidgets import QMessageBox, QSystemTrayIcon, QMenu, QApplication
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon, QAction
from constants import current_theme, THEMES

class NotificationManager:
    def __init__(self):
        self.tray_icon = None
        self.setup_tray_icon()

    def setup_tray_icon(self):
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_icon = QSystemTrayIcon()
            # Basit bir ikon oluştur (gerçek projede dosyadan yüklenmeli)
            self.tray_icon.setIcon(QApplication.windowIcon())
            
            # Tray menüsü
            tray_menu = QMenu()
            
            show_action = QAction("Göster", tray_menu)
            show_action.triggered.connect(self.show_main_window)
            tray_menu.addAction(show_action)
            
            quit_action = QAction("Çıkış", tray_menu)
            quit_action.triggered.connect(QApplication.quit)
            tray_menu.addAction(quit_action)
            
            self.tray_icon.setContextMenu(tray_menu)
            self.tray_icon.show()

    def show_main_window(self):
        from main_window import MainWindow
        if MainWindow.instance:
            MainWindow.instance.show()
            MainWindow.instance.raise_()
            MainWindow.instance.activateWindow()

    def show_notification(self, title, message, duration=5000, message_type="info"):
        """Gelişmiş bildirim gösterimi"""
        theme = THEMES.get(current_theme, THEMES["dark"])
        
        # System tray notification
        if self.tray_icon:
            icon_type = {
                "info": QSystemTrayIcon.Information,
                "warning": QSystemTrayIcon.Warning,
                "error": QSystemTrayIcon.Critical,
                "success": QSystemTrayIcon.Information
            }.get(message_type, QSystemTrayIcon.Information)
            
            self.tray_icon.showMessage(title, message, icon_type, duration)

        # Message box (opsiyonel)
        if message_type == "error":
            QMessageBox.critical(None, title, message)
        elif message_type == "warning":
            QMessageBox.warning(None, title, message)
        else:
            # Toast benzeri mesaj (basit implementasyon)
            msg_box = QMessageBox()
            msg_box.setWindowTitle(title)
            msg_box.setText(message)
            msg_box.setStandardButtons(QMessageBox.Ok)
            
            # Stil uygula
            if message_type == "success":
                msg_box.setStyleSheet(f"QMessageBox {{ background-color: {theme['success']}; }}")
            elif message_type == "warning":
                msg_box.setStyleSheet(f"QMessageBox {{ background-color: {theme['warning']}; }}")
            elif message_type == "error":
                msg_box.setStyleSheet(f"QMessageBox {{ background-color: {theme['error']}; }}")
            
            # Otomatik kapanma
            if duration > 0:
                QTimer.singleShot(duration, msg_box.accept)
            
            msg_box.exec()

# Global instance
notification_manager = NotificationManager()