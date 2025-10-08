# logger.py
# Loglama işlemleri

from datetime import datetime
from constants import LOG_FILE, CHANGELOG_FILE

class Logger:
    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)

    def log_changelog(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        with open(CHANGELOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)