# config_manager.py
# Konfigürasyon ve kullanıcı yönetimi (Türkçe varsayılan)

import os
from datetime import datetime
from utils import safe_read_json, safe_write_json, hash_password, init_users
from constants import USERS_FILE, CONFIG_FILE, SESSION_FILE, THEMES, debugger_on, current_user, current_theme, LANGUAGES

class ConfigManager:
    def __init__(self):
        self.init_users()

    def init_users(self):
        init_users()

    def load_users(self):
        return safe_read_json(USERS_FILE, {})

    def save_users(self, users):
        return safe_write_json(USERS_FILE, users)

    def load_config(self):
        global debugger_on
        # TÜRKÇE VARSAYILAN
        config = safe_read_json(CONFIG_FILE, {
            'theme': 'dark',
            'language': 'tr',  # VARSAYILAN TÜRKÇE
            'auto_backup': True,
            'notification_sound': True,
            'startup_message': True,
            'window_size': '1400x800',
            'debugger': False,
            'font_size': 12,
            'auto_save': True,
            'backup_interval': 24,
            'max_log_size': 10
        })
        debugger_on = config.get('debugger', False)
        return config

    def save_config(self, config):
        return safe_write_json(CONFIG_FILE, config)

    def get_theme(self):
        return THEMES.get(current_theme, THEMES["dark"])

    def get_language(self):
        config = self.load_config()
        lang_key = config.get('language', 'tr')  # VARSAYILAN TÜRKÇE
        return LANGUAGES.get(lang_key, LANGUAGES['tr'])

    def save_session(self, username):
        session = {
            "username": username, 
            "timestamp": datetime.now().isoformat(),
            "version": "1.0"
        }
        return safe_write_json(SESSION_FILE, session)

    def clear_session(self):
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        return True

    def load_session(self):
        global current_user, current_theme
        session = safe_read_json(SESSION_FILE)
        if session and session.get("username"):
            username = session.get("username")
            users = self.load_users()
            if username in users:
                current_user = username
                current_theme = users[username].get('theme', 'dark')
                
                # Kullanıcı istatistiklerini güncelle
                users[username]['last_login'] = datetime.now().isoformat()
                users[username]['login_count'] = users[username].get('login_count', 0) + 1
                self.save_users(users)
                return True
        
        self.clear_session()
        return False

    def get_user_display_name(self, username):
        users = self.load_users()
        user_data = users.get(username, {})
        return user_data.get('display_name', username)