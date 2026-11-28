import webview
import time
import os

# Твой стиль сохраняю, структуру не меняю
def watch(window):
    print("Окно открыто. Введите данные и подтвердите вход...")
    
    while True:
        time.sleep(1) 
        cookies = window.get_cookies()
        all_cookies_str = str(cookies)
        
        if "__Secure-3PSID" in all_cookies_str:
            print("\n✅ Система подтвердила вход! Сохраняю данные...")
            
            # На Андроиде важно писать в доступную папку, а не просто в корень
            # Сохраним в папку со скриптом
            file_path = os.path.join(os.path.dirname(__file__), "cookies.txt")
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("# Netscape HTTP Cookie File\n")
                f.write("# This file is generated for yt-dlp\n\n")
                
                for c_obj in cookies:
                    # В некоторых мобильных движках c_obj это уже словарь, в других - объект Morsel
                    # Оставляю твой способ перебора
                    for name, morsel in c_obj.items():
                        # Для Андроида иногда domain пустой, ставим заглушку
                        domain = morsel.get('domain') or ".google.com"
                        if not domain.startswith('.'):
                            domain = "." + domain
                            
                        path = morsel.get('path') or "/"
                        secure = "TRUE" if morsel.get('secure') else "FALSE"
                        expires = "2147483647"
                        
                        f.write(f"{domain}\tTRUE\t{path}\t{secure}\t{expires}\t{name}\t{morsel.value}\n")
            
            print(f"💾 Файл сохранен: {file_path}")
            
            time.sleep(2)
            window.destroy()
            break

# На мобилках часто нужно явно указывать юзер-агент, иначе Google выдаст "Браузер не поддерживается"
user_agent = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Mobile Safari/537.36'

window = webview.create_window(
    'Вход в YouTube', 
    'https://accounts.google.com/ServiceLogin?service=youtube',
    user_agent=user_agent
)

# На Андроиде для webview лучше использовать gui='android' если ставишь через BeeWare
# Но если просто пускаешь через интерпретатор, оставляй по дефолту
webview.start(watch, window)