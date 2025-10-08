# thread_manager.py
# Thread yönetimi

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QMessageBox
from constants import active_threads

class NotificationThread(QThread):
    notify = Signal(str, str, int)

    def __init__(self, message, type_, duration):
        super().__init__()
        self.message = message
        self.type_ = type_
        self.duration = duration

    def run(self):
        self.notify.emit(self.message, self.type_, self.duration)

class ThreadManager:
    def __init__(self):
        self.active_threads = active_threads

    def show_notification(self, message, type_="info", duration=5000):
        thread = NotificationThread(message, type_, duration)
        thread.notify.connect(lambda m, t, d: QMessageBox.information(None, t.capitalize(), m))
        thread.finished.connect(lambda: self.active_threads.remove(thread) if thread in self.active_threads else None)
        self.active_threads.append(thread)
        thread.start()

    def cleanup(self):
        for thread in self.active_threads[:]:
            if thread.isRunning():
                thread.quit()
                thread.wait()
            self.active_threads.remove(thread)