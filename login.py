import webview, time, datetime, os

def watch(window):
    while True:
        time.sleep(0.5)
        try:
            ck = window.get_cookies()
            if ck and any("__Secure-3PSID" in str(c) for c in ck):
                with open("cookies.txt", "w", encoding="utf-8") as f:
                    f.write("# Netscape HTTP Cookie File\n\n")
                    for obj in ck:
                        for n, m in obj.items():
                            d = m.get('domain') or '.google.com'
                            exp = m.get('expires')
                            if isinstance(exp, str):
                                try: v = int(datetime.datetime.strptime(exp.strip(), "%a, %d %b %Y %H:%M:%S GMT").timestamp())
                                except: v = 2147483647
                            else: v = int(exp) if exp else 2147483647
                            f.write(f"{d}\t{'TRUE' if d.startswith('.') else 'FALSE'}\t{m.get('path','/')}\t"
                                    f"{'TRUE' if m.get('secure') else 'FALSE'}\t{v}\t{n}\t{m.value}\n")
                window.destroy()
                os._exit(0) # Успех (код 0)
        except:
            break # Если окно закрыто или произошла ошибка URI
    os._exit(1) # Закрыто без входа (код 1)

def start_login_process(coords):
    # ПРОВЕРЬ ССЫЛКУ ТУТ! Она должна быть полной.
    url = 'https://accounts.google.com/ServiceLogin?service=youtube'
    
    window = webview.create_window(
        'Вход в Google', 
        url=url, 
        width=500, height=600, 
        x=coords['x'], y=coords['y']
    )
    webview.start(watch, window)