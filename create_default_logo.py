# create_default_logo.py
# Varsayılan logo oluştur

import os
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont
from PySide6.QtCore import Qt
from constants import LOGIN_LOGO_FILE
from utils import ensure_directories  # DÜZELTİLDİ: utils'tan import et

def create_default_logo():
    """Varsayılan logo oluştur"""
    ensure_directories()
    
    # Logo oluştur
    pixmap = QPixmap(200, 200)
    pixmap.fill(Qt.transparent)
    
    painter = QPainter(pixmap)
    
    # Arka plan
    painter.setBrush(QColor(52, 152, 219))  # Mavi
    painter.setPen(Qt.NoPen)
    painter.drawRoundedRect(0, 0, 200, 200, 20, 20)
    
    # Logo içeriği
    painter.setPen(QColor(255, 255, 255))
    painter.setFont(QFont("Arial", 24, QFont.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "W\nB\nZ")
    
    painter.end()
    
    # Kaydet
    pixmap.save(LOGIN_LOGO_FILE, "PNG")
    print(f"Varsayılan logo oluşturuldu: {LOGIN_LOGO_FILE}")

if __name__ == "__main__":
    create_default_logo()