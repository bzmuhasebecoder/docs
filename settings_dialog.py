# settings_dialog.py
# Profesyonel Ayarlar ekranı

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton, 
                               QLineEdit, QComboBox, QCheckBox, QLabel, QGroupBox, QSpinBox,
                               QTabWidget, QWidget)
from PySide6.QtCore import Qt
from config_manager import ConfigManager
from logger import Logger
from thread_manager import ThreadManager
from constants import THEMES, current_theme, debugger_on, LANGUAGES

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.thread_manager = ThreadManager()
        self.lang = self.config_manager.get_language()
        self.setWindowTitle("⚙️ Ayarlar / Settings")
        self.setFixedSize(600, 700)
        self.center()
        self.apply_style()
        self.init_ui()

    def center(self):
        frame = self.frameGeometry()
        screen = self.screen().geometry()
        frame.moveCenter(screen.center())
        self.move(frame.topLeft())
    
    def apply_style(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e2e;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 13px;
            }
            QGroupBox {
                color: #667eea;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #4a90e2;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QComboBox, QSpinBox, QLineEdit {
                background-color: #2d2d44;
                color: #ecf0f1;
                border: 2px solid #4a90e2;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QComboBox:hover, QSpinBox:hover, QLineEdit:hover {
                border-color: #667eea;
            }
            QCheckBox {
                color: #ecf0f1;
                font-size: 13px;
                spacing: 8px;
            }
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
            QPushButton#saveBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QTabWidget::pane {
                border: 2px solid #4a90e2;
                border-radius: 6px;
                background-color: #2d2d44;
            }
            QTabBar::tab {
                background-color: #2d2d44;
                color: #ecf0f1;
                padding: 10px 20px;
                border: 2px solid #4a90e2;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
        """)

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Başlık
        title = QLabel("⚙️ Ayarlar / Settings")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #667eea; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab Widget
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # TAB 1: Genel Ayarlar
        general_tab = QWidget()
        general_layout = QVBoxLayout()
        general_tab.setLayout(general_layout)
        
        config = self.config_manager.load_config()

        # Dil Grubu
        lang_group = QGroupBox("🌍 Dil / Language")
        lang_layout = QFormLayout()
        self.language_combo = QComboBox()
        self.language_combo.addItem("🇹🇷 Türkçe", "tr")
        self.language_combo.addItem("🇬🇧 English", "en")
        current_lang = config.get('language', 'tr')
        self.language_combo.setCurrentIndex(0 if current_lang == 'tr' else 1)
        lang_layout.addRow("Dil Seçimi:", self.language_combo)
        lang_group.setLayout(lang_layout)
        general_layout.addWidget(lang_group)

        # Tema Grubu
        theme_group = QGroupBox("🎨 Tema / Theme")
        theme_layout = QFormLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("🌙 Koyu / Dark", "dark")
        self.theme_combo.addItem("☀️ Açık / Light", "light")
        self.theme_combo.setCurrentIndex(0 if current_theme == 'dark' else 1)
        theme_layout.addRow("Tema:", self.theme_combo)
        theme_group.setLayout(theme_layout)
        general_layout.addWidget(theme_group)

        # Görünüm Grubu
        appearance_group = QGroupBox("👁️ Görünüm / Appearance")
        appearance_layout = QFormLayout()
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 20)
        self.font_size_spin.setValue(config.get('font_size', 12))
        appearance_layout.addRow("Font Boyutu:", self.font_size_spin)
        appearance_group.setLayout(appearance_layout)
        general_layout.addWidget(appearance_group)

        general_layout.addStretch()
        tabs.addTab(general_tab, "🏠 Genel")

        # TAB 2: Yedekleme
        backup_tab = QWidget()
        backup_layout = QVBoxLayout()
        backup_tab.setLayout(backup_layout)

        backup_group = QGroupBox("💾 Yedekleme Ayarları")
        backup_form = QFormLayout()
        
        self.auto_backup_cb = QCheckBox("Otomatik Yedekleme")
        self.auto_backup_cb.setChecked(config.get('auto_backup', True))
        backup_form.addRow(self.auto_backup_cb)
        
        self.backup_interval_spin = QSpinBox()
        self.backup_interval_spin.setRange(1, 168)
        self.backup_interval_spin.setValue(config.get('backup_interval', 24))
        self.backup_interval_spin.setSuffix(" saat")
        backup_form.addRow("Yedekleme Aralığı:", self.backup_interval_spin)
        
        backup_group.setLayout(backup_form)
        backup_layout.addWidget(backup_group)
        backup_layout.addStretch()
        tabs.addTab(backup_tab, "💾 Yedekleme")

        # TAB 3: Bildirimler
        notif_tab = QWidget()
        notif_layout = QVBoxLayout()
        notif_tab.setLayout(notif_layout)

        notif_group = QGroupBox("🔔 Bildirim Ayarları")
        notif_form = QVBoxLayout()
        
        self.notification_sound_cb = QCheckBox("🔊 Bildirim Sesi")
        self.notification_sound_cb.setChecked(config.get('notification_sound', True))
        notif_form.addWidget(self.notification_sound_cb)
        
        self.startup_message_cb = QCheckBox("📢 Başlangıç Mesajı")
        self.startup_message_cb.setChecked(config.get('startup_message', True))
        notif_form.addWidget(self.startup_message_cb)
        
        notif_group.setLayout(notif_form)
        notif_layout.addWidget(notif_group)
        notif_layout.addStretch()
        tabs.addTab(notif_tab, "🔔 Bildirimler")

        # TAB 4: Gelişmiş
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout()
        advanced_tab.setLayout(advanced_layout)

        advanced_group = QGroupBox("⚡ Gelişmiş Ayarlar")
        advanced_form = QVBoxLayout()
        
        self.debugger_cb = QCheckBox("🐛 Debug Modu")
        self.debugger_cb.setChecked(debugger_on)
        advanced_form.addWidget(self.debugger_cb)
        
        self.auto_save_cb = QCheckBox("💾 Otomatik Kaydetme")
        self.auto_save_cb.setChecked(config.get('auto_save', True))
        advanced_form.addWidget(self.auto_save_cb)
        
        advanced_group.setLayout(advanced_form)
        advanced_layout.addWidget(advanced_group)
        advanced_layout.addStretch()
        tabs.addTab(advanced_tab, "⚡ Gelişmiş")

        # Kaydet Butonu
        button_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("❌ İptal")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("✅ Kaydet ve Uygula")
        save_btn.setObjectName("saveBtn")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)

    def save_settings(self):
        global current_theme, debugger_on
        config = self.config_manager.load_config()
        
        font_size = self.font_size_spin.value()
        backup_interval = self.backup_interval_spin.value()
        
        # ComboBox'tan data al
        selected_theme = self.theme_combo.currentData()
        selected_lang = self.language_combo.currentData()
        
        current_theme = selected_theme
        debugger_on = self.debugger_cb.isChecked()
        
        config.update({
            'theme': selected_theme,
            'language': selected_lang,
            'debugger': debugger_on,
            'auto_backup': self.auto_backup_cb.isChecked(),
            'notification_sound': self.notification_sound_cb.isChecked(),
            'startup_message': self.startup_message_cb.isChecked(),
            'font_size': font_size,
            'auto_save': self.auto_save_cb.isChecked(),
            'backup_interval': backup_interval
        })
        self.config_manager.save_config(config)
        self.logger.log_changelog("Settings updated")
        self.thread_manager.show_notification("Success", "✅ Ayarlar kaydedildi! Yeniden başlatın.", 5000)
        self.accept()
        if self.parent():
            self.parent().apply_theme()

    def closeEvent(self, event):
        self.thread_manager.cleanup()
        event.accept()