# НИКАКИХ импортов tkinter в начале!
import flet as ft

def get_path(system, page: ft.Page):
    # Проверяем через page.platform — это надежнее на мобилах
    if page.platform == ft.PagePlatform.WINDOWS or system == "Windows":
        try:
            # Импортируем только здесь!
            from tkinter import filedialog, Tk
            root = Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            path = filedialog.askdirectory(mustexist=True)
            root.destroy()
            return path
        except Exception as e:
            # Если на ПК что-то пошло не так, вернем просто папку рядом
            return "./downloads"
    
    # Если мы на Андроид
    elif page.platform == ft.PagePlatform.ANDROID:
        return "/storage/emulated/0/Download/ZafiraDownloader"
    
    # Запасной вариант
    return "/storage/emulated/0/Download"