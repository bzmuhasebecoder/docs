# constants.py
# Sabitler ve temalar (Türkçe varsayılan)

import os

# %APPDATA% klasörünü kullan (Windows)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APPDATA_ROOT = os.getenv('APPDATA') or os.path.expanduser('~')
APP_DATA_DIR = os.path.join(APPDATA_ROOT, "WicentaBZ")
SCRIPTS_DIR = os.path.join(APP_DATA_DIR, "scripts")
LOGO_FILE = os.path.join(APP_DATA_DIR, "logo.png")
LOGIN_LOGO_FILE = os.path.join(APP_DATA_DIR, "login_logo.png")
TEMPLATES_DIR = os.path.join(APP_DATA_DIR, "templates")
BACKUP_DIR = os.path.join(APP_DATA_DIR, "backups")
LOG_FILE = os.path.join(APP_DATA_DIR, "log.txt")
CHANGELOG_FILE = os.path.join(APP_DATA_DIR, "changelog.txt")
USERS_FILE = os.path.join(APP_DATA_DIR, "users.json")
CONFIG_FILE = os.path.join(APP_DATA_DIR, "config.json")
SESSION_FILE = os.path.join(APP_DATA_DIR, "session.json")

current_user = None
app = None
debugger_on = False
current_theme = "dark"
active_threads = []

# Temalar (qdarkstyle dark/light tabanlı, gradient renkler eklendi)
THEMES = {
    "dark": {
        "bg": "#1e1e2f",
        "fg": "#ffffff",
        "button": "#4a90e2",
        "gradient": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3b82f6, stop:1 #1e40af)",
        "panel": "#2d2d44",
        "accent": "#00d4aa",
        "success": "#10b981",
        "warning": "#f59e0b",
        "error": "#ef4444"
    },
    "light": {
        "bg": "#f0f2f5",
        "fg": "#000000",
        "button": "#357abd",
        "gradient": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #e2e8f0, stop:1 #cbd5e1)",
        "panel": "#e2e8f0",
        "accent": "#10b981",
        "success": "#059669",
        "warning": "#d97706",
        "error": "#dc2626"
    }
}

# Diller (TÜRKÇE VARSAYILAN)
LANGUAGES = {
    'tr': {
        'login': 'Giriş Yap',
        'username': 'Kullanıcı Adı',
        'password': 'Şifre',
        'remember_me': 'Beni Hatırla',
        'register': 'Kayıt Ol',
        'welcome': 'Hoş Geldiniz',
        'error': 'Hata',
        'success': 'Başarılı',
        'warning': 'Uyarı',
        'account': 'Hesap',
        'scripts': 'Script Sayısı',
        'logins': 'Giriş Sayısı',
        'last_login': 'Son Giriş',
        'add_script': 'Script Ekle',
        'run': 'Çalıştır',
        'delete': 'Sil',
        'create_template': 'Şablon Oluştur',
        'backup': 'Yedekle',
        'export': 'Export Et',
        'clear_log': 'Log Temizle',
        'logout': 'Çıkış Yap',
        'settings': 'Ayarlar',
        'admin': 'Yönetici',
        'search_scripts': 'Script Ara...',
        'select_script': 'Script Seçin!',
        'script_added': 'Script eklendi!',
        'script_deleted': 'Script silindi!',
        'script_run': 'Script çalıştırıldı!',
        'template_created': 'Şablon oluşturuldu!',
        'backup_created': 'Yedek oluşturuldu!',
        'export_completed': 'Export tamamlandı!',
        'log_cleared': 'Log temizlendi!',
        'admin_access_only': 'Sadece admin erişimi!',
        'logout_confirm': 'Çıkış yapılsın mı?',
        'all_fields_required': 'Tüm alanlar gerekli!',
        'password_min_length': 'Şifre en az 4 karakter olmalı!',
        'username_exists': 'Kullanıcı adı zaten var!',
        'account_created': 'Hesap oluşturuldu!',
        'invalid_password': 'Geçersiz şifre!',
        'user_not_found': 'Kullanıcı bulunamadı!',
        'select_user': 'Kullanıcı seçin!',
        'cannot_change_own_role': 'Kendi rolünüzü değiştiremezsiniz!',
        'cannot_delete_self_or_admin': 'Kendinizi veya admini silemezsiniz!',
        'user_deleted': 'Kullanıcı silindi!',
        'logo_updated': 'Logo güncellendi!',
        'settings_saved': 'Ayarlar kaydedildi!'
    },
    'en': {
        'login': 'Login',
        'username': 'Username',
        'password': 'Password',
        'remember_me': 'Remember Me',
        'register': 'Register',
        'welcome': 'Welcome',
        'error': 'Error',
        'success': 'Success',
        'warning': 'Warning',
        'account': 'Account',
        'scripts': 'Scripts',
        'logins': 'Logins',
        'last_login': 'Last Login',
        'add_script': 'Add Script',
        'run': 'Run',
        'delete': 'Delete',
        'create_template': 'Create Template',
        'backup': 'Backup',
        'export': 'Export',
        'clear_log': 'Clear Log',
        'logout': 'Logout',
        'settings': 'Settings',
        'admin': 'Admin',
        'search_scripts': 'Search Scripts...',
        'select_script': 'Select a script!',
        'script_added': 'Script added!',
        'script_deleted': 'Script deleted!',
        'script_run': 'Script run!',
        'template_created': 'Template created!',
        'backup_created': 'Backup created!',
        'export_completed': 'Export completed!',
        'log_cleared': 'Log cleared!',
        'admin_access_only': 'Admin access only!',
        'logout_confirm': 'Logout now?',
        'all_fields_required': 'All fields required!',
        'password_min_length': 'Password must be at least 4 characters!',
        'username_exists': 'Username already exists!',
        'account_created': 'Account created!',
        'invalid_password': 'Invalid password!',
        'user_not_found': 'User not found!',
        'select_user': 'Select a user!',
        'cannot_change_own_role': 'Cannot change your own role!',
        'cannot_delete_self_or_admin': 'Cannot delete self or admin!',
        'user_deleted': 'User deleted!',
        'logo_updated': 'Logo updated!',
        'settings_saved': 'Settings saved!'
    }
}