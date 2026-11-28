import platform

_lock = None

def stay_alive(on=True):
    """Включает (True) или выключает (False) режим 'не спать' на Android"""
    global _lock
    if platform.system() == "Linux": # Android определяется как Linux
        try:
            from jnius import autoclass
            activity = autoclass('org.kivy.android.PythonActivity').mActivity
            pm = activity.getSystemService(autoclass('android.content.Context').POWER_SERVICE)
            if on and _lock is None:
                _lock = pm.newWakeLock(1, "Zafira:Lock") # 1 — это PARTIAL_WAKE_LOCK
                _lock.acquire()
            elif not on and _lock:
                if _lock.isHeld(): _lock.release()
                _lock = None
        except: pass