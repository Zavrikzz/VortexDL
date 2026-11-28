import yt_dlp
import threading
import time
import os
import re
import imageio_ffmpeg
import bg


def save(target, path, bar=None, txt=None, ffmpeg_exe=None):
    bg.stay_alive(True)

    if ffmpeg_exe is None:
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def hook(d):
        if d['status'] == 'downloading':
            try:
                if bar:
                    p = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_percent_str', '0%')).replace('%', '').strip()
                    bar.value = float(p) / 100
            except Exception:
                pass
        elif d['status'] == 'finished' and txt:
            txt.value = "Финализация..."

    cookie_file = "cookies.txt"

    base_opts = {
        'ffmpeg_location': ffmpeg_exe,
        'quiet': True,
        'no_warnings': True,
        'progress_hooks': [hook],
        'nopart': True,
        'cachedir': False,
        'overwrites': False,
        'nooverwrites': True,
        'fixup': 'detect_or_warn',
        'restrictfilenames': True,
        'outtmpl': os.path.join(path, '%(title).150B.%(ext)s'),
        'retries': 10,
        'fragment_retries': 10,
        'concurrent_fragment_downloads': 3,
        'socket_timeout': 30,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
        'http_headers': {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
        },
        'format': 'bv*+ba/b',
        'merge_output_format': 'mp4',
    }

    if os.path.exists(cookie_file):
        base_opts['cookiefile'] = cookie_file

    try:
        os.makedirs(path, exist_ok=True)
        download_list = []

        if os.path.exists(target) and target.endswith('.txt'):
            with open(target, "r", encoding="utf-8") as f:
                download_list = [line.strip() for line in f if line.strip()]
        else:
            download_list.append(target)

        total_items = len(download_list)
        errors_count = 0

        for index, item in enumerate(download_list, start=1):
            opts = base_opts.copy()

            if not item.startswith(('http://', 'https://')):
                opts['default_search'] = 'ytsearch1'
            else:
                opts['default_search'] = 'auto'

            if total_items > 1 and txt:
                txt.value = f"Скачивание [{index}/{total_items}]: {item[:30]}..."
            elif txt:
                txt.value = "Идет скачивание..."

            with yt_dlp.YoutubeDL(opts) as ydl:
                try:
                    ydl.download([item])
                except Exception as download_error:
                    errors_count += 1
                    print(f"Ошибка при скачивании {item}: {download_error}")

        if txt:
            if errors_count > 0:
                txt.value = f"Готово, но с ошибками: {errors_count} из {total_items}"
            else:
                txt.value = "Готово! Всё скачано!"

    except Exception as e:
        if txt:
            txt.value = f"Ошибка: {e}"
    finally:
        bg.stay_alive(False)


def start_download(target, path, bar=None, txt=None, btn=None, ffmpeg_exe=None):
    def work():
        if btn:
            btn.disabled = True
        if bar:
            bar.visible, bar.value = True, None
        if txt:
            txt.value = "Подготовка..."
        save(target, path, bar, txt, ffmpeg_exe=ffmpeg_exe)
        time.sleep(2)
        if bar:
            bar.visible = False
        if btn:
            btn.disabled = False

    threading.Thread(target=work, daemon=True).start()