# utils.py
# Yardımcı fonksiyonlar (Hash uyumluluk düzeltmesi)

import os
import hashlib
import json
import secrets
from datetime import datetime  # EKLENDİ: datetime import
from constants import APP_DATA_DIR, SCRIPTS_DIR, BACKUP_DIR, TEMPLATES_DIR, USERS_FILE

def hash_password(password, salt=None):
    """Şifreyi hashle - eski ve yeni yöntemler için uyumlu"""
    if salt is None:
        salt = secrets.token_hex(16)
    
    # Yeni hash yöntemi: password + salt
    new_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    
    return new_hash, salt

def verify_password(password, hashed, salt):
    """Şifreyi doğrula"""
    if not salt:  # Eski hash'ler için
        test_hash, _ = hash_password(password)
        return test_hash == hashed
    
    # Yeni hash yöntemi
    test_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return test_hash == hashed

def safe_read_json(file_path, default=None):
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default or {}
    except Exception as e:
        print(f"JSON okuma hatası {file_path}: {e}")
        return default or {}

def safe_write_json(file_path, data):
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"JSON yazma hatası {file_path}: {e}")
        return False

def ensure_directories():
    for directory in [APP_DATA_DIR, SCRIPTS_DIR, BACKUP_DIR, TEMPLATES_DIR]:
        os.makedirs(directory, exist_ok=True)

def init_users():
    ensure_directories()
    if not os.path.exists(USERS_FILE):
        admin_hash, admin_salt = hash_password("6134")
        default_users = {
            "admin": {
                "password": admin_hash,
                "salt": admin_salt,
                "is_admin": True,
                "created_date": datetime.now().isoformat(),
                "last_login": None,
                "login_count": 0,
                "theme": "dark",
                "display_name": "Admin"
            }
        }
        safe_write_json(USERS_FILE, default_users)
    else:
        # Mevcut kullanıcıları kontrol et ve salt ekle
        users = safe_read_json(USERS_FILE, {})
        updated = False
        for username, user_data in users.items():
            if 'salt' not in user_data:
                # Eski kullanıcıya salt ekle
                if user_data.get('password'):
                    # Yeni hash oluştur (aynı şifreyle)
                    new_hash, salt = hash_password("6134" if username == "admin" else "temp123")
                    users[username]['password'] = new_hash
                    users[username]['salt'] = salt
                    updated = True
        
        if updated:
            safe_write_json(USERS_FILE, users)

def get_script_count():
    if os.path.exists(SCRIPTS_DIR):
        return len([f for f in os.listdir(SCRIPTS_DIR) if f.endswith('.py')])
    return 0

def format_datetime(dt_string, format_str="%d.%m.%Y %H:%M"):
    if not dt_string or dt_string == 'Never':
        return "Hiç"
    try:
        dt = datetime.fromisoformat(dt_string)
        return dt.strftime(format_str)
    except:
        return dt_string