import json
import requests

# Данные твоего плейлиста
USER = "momaroma1"
PLAYLIST_ID = "3"

# Мобильное API Яндекса для публичных плейлистов
url = f"https://api.music.yandex.net/users/{USER}/playlists/{PLAYLIST_ID}"

headers = {
    "User-Agent": "Yandex-Music-API",
    "Accept": "application/json"
}

try:
    print("⏳ Подключаюсь к мобильному API Яндекс Музыки...")
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"❌ Ошибка API: Код {response.status_code}")
        print("Возможно, плейлист приватный или Яндекс изменил допуск.")
    else:
        try:
            data = response.json()
        except json.JSONDecodeError:
            print("❌ Не удалось распарсить JSON. Ответ от сервера не является корректным.")
            data = {}

        if data:
            result_data = data.get("result", {})
            tracks = result_data.get("tracks", [])
            playlist_title = result_data.get("title", "Мне нравится")
            
            if not tracks:
                print("❌ В плейлисте не найдено треков или он скрыт настройками приватности.")
            else:
                print(f"🎵 Плейлист: {playlist_title}")
                print(f"📊 Найдено треков: {len(tracks)}\n")
                print("=== СБОР ТРЕКОВ ===")
                
                with open("yandex_tracks.txt", "w", encoding="utf-8") as file:
                    for index, track_data in enumerate(tracks, start=1):
                        track = track_data.get("track", {})
                        title = track.get("title", "Неизвестный трек")
                        
                        version = track.get("version")
                        if version:
                            title = f"{title} ({version})"
                        
                        artists_list = track.get("artists", [])
                        artists = ", ".join([artist.get("name") for artist in artists_list if artist.get("name")])
                        
                        # Для экрана оставляем красивый вывод с цифрами
                        track_info = f"{index}. {artists} — {title}"
                        print(track_info)
                        
                        # ИСПРАВЛЕНО: Пишем в файл с пометкой [AUDIO] и без номеров для удобного поиска
                        file.write(f"[AUDIO] {artists} — {title}\n")
                        
                print("\n✅ Всё готово! Список треков с пометками успешно сохранен в 'yandex_tracks.txt'")

except Exception as e:
    print(f"❌ Произошла критическая ошибка: {e}")