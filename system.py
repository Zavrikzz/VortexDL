import platform
import os

def get_detailed_os():
    sys = platform.system()
    
    # 1. Проверяем на Андроид (самый специфичный случай Линукса)
    if "ANDROID_ROOT" in os.environ:
        return "Android"
    
    # 2. Windows
    if sys == "Windows":
        return "Windows"
    
    # 3. Если это Линукс, достаем название дистрибутива (Ubuntu, Arch и т.д.)
    if sys == "Linux":
        try:
            # Пытаемся достать ID из /etc/os-release
            info = platform.freedesktop_os_release()
            return info.get('ID', 'Linux').capitalize()
        except (AttributeError, FileNotFoundError):
            return "Linux"
            
    # 4. Если это Мак
    if sys == "Darwin":
        return "macOS"
        
    # 5. Резервный вариант (если прилетит что-то совсем странное)
    return sys

# Записываем результат в переменную, чтобы другие файлы могли её импортировать
system = get_detailed_os()

# Печатаем для проверки, если запускаем сам файл
if __name__ == "__main__":
    print(f"Дистрибутив: {system}")