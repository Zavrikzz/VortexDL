import os
import subprocess
import urllib.parse

# === НАСТРОЙКИ ===
# Имя локальной папки, куда подтянется репозиторий для проверки файлов
LOCAL_REPO_FOLDER = "git_music_repo"
PLAYLIST_NAME = "github_playlist.m3u"


def parse_github_url(url):
    """Разбирает ссылку на гитхаб, чтобы достать никнейм и имя репозитория"""
    url = url.strip().rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]

    parts = url.split("github.com/")
    if len(parts) < 2:
        return None, None

    sub_parts = parts[1].split("/")
    if len(sub_parts) < 2:
        return None, None

    return sub_parts[0], sub_parts[1]


def run_git_cmd(cmd_list, cwd=None):
    """Безопасно запускает команды Git и возвращает результат"""
    result = subprocess.run(
        cmd_list,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.returncode == 0, result.stderr


def main():
    print("🎵 Скрипт автоматического создания плейлиста из GitHub 🎵")
    print("-" * 50)

    # Запрашиваем ссылку (по умолчанию подставится твоя)
    user_url = input(
        "Вставьте ссылку на репозиторий (или Enter для https://github.com/Zavrikzz/ww): "
    ).strip()
    if not user_url:
        user_url = "https://github.com/Zavrikzz/ww"

    username, repo_name = parse_github_url(user_url)
    if not username or not repo_name:
        print("❌ Ошибка: Неверный формат ссылки на GitHub!")
        return

    git_remote_url = f"https://github.com/{username}/{repo_name}.git"
    base_raw_url = (
        f"https://raw.githubusercontent.com/{username}/{repo_name}/main/"
    )

    print(f"👤 Пользователь: {username}")
    print(f"📦 Репозиторий: {repo_name}")
    print("-" * 50)

    # === ШАГ 1: Синхронизация файлов с облака ===
    if not os.path.exists(os.path.join(LOCAL_REPO_FOLDER, ".git")):
        print(f"📥 Клонирую репозиторий {repo_name} с GitHub...")
        # Если папка была пуста, подчищаем её для clone
        if os.path.exists(LOCAL_REPO_FOLDER) and not os.listdir(
            LOCAL_REPO_FOLDER
        ):
            os.rmdir(LOCAL_REPO_FOLDER)

        ok, err = run_git_cmd(["git", "clone", git_remote_url, LOCAL_REPO_FOLDER])
        if not ok:
            print(f"❌ Ошибка клонирования: {err}")
            return
    else:
        print("🔄 Репозиторий уже существует локально. Подтягиваю свежие файлы (pull)...")
        ok, err = run_git_cmd(["git", "pull", "origin", "main"], LOCAL_REPO_FOLDER)
        if not ok:
            print(f"⚠️ Предупреждение при обновлении (pull): {err}")

    # === ШАГ 2: Чтение списка файлов ===
    print("🔍 Сканирую файлы в репозитории...")
    all_files = os.listdir(LOCAL_REPO_FOLDER)
    mp3_files = [f for f in all_files if f.lower().endswith(".mp3")]

    if not mp3_files:
        print("❌ В твоем репозитории на GitHub не найдено MP3 файлов!")
        return

    print(f"📊 Найдено аудиофайлов: {len(mp3_files)}")

    # === ШАГ 3: Создание плейлиста ===
    playlist_path = os.path.join(LOCAL_REPO_FOLDER, PLAYLIST_NAME)
    print(f"📝 Формирую интернет-плейлист '{PLAYLIST_NAME}'...")

    with open(playlist_path, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n\n")
        for file in mp3_files:
            track_title = os.path.splitext(file)[0]
            # Кодируем пробелы и кириллицу для сетевых URL
            encoded_file_name = urllib.parse.quote(file)
            direct_link = base_raw_url + encoded_file_name

            f.write(f"#EXTINF:-1,{track_title}\n")
            f.write(f"{direct_link}\n\n")

    print("✅ Плейлист успешно сгенерирован локально!")
    print("-" * 50)

    # === ШАГ 4: Отправка плейлиста на GitHub ===
    print("🚀 Отправляю обновленный плейлист на GitHub...")

    run_git_cmd(["git", "add", PLAYLIST_NAME], LOCAL_REPO_FOLDER)

    # Проверяем, изменился ли файл, чтобы не делать пустых коммитов
    status = subprocess.run(
        ["git", "status", "--porcelain", PLAYLIST_NAME],
        cwd=LOCAL_REPO_FOLDER,
        stdout=subprocess.PIPE,
        text=True,
    )

    if status.stdout.strip():
        run_git_cmd(
            ["git", "commit", "-m", "Auto-updated cloud playlist via script"],
            LOCAL_REPO_FOLDER,
        )
        print("[Git] Изменения закоммичены.")
    else:
        print("⚡ Плейлист не менялся, но проверяю отправку...")

    # Отправляем на сервер (без ключа -f, так как мы сделали pull и конфликтов быть не может)
    ok, err = run_git_cmd(["git", "push", "origin", "main"], LOCAL_REPO_FOLDER)

    if ok:
        final_link = base_raw_url + PLAYLIST_NAME
        print("\n" + "=" * 60)
        print("🎉 ВСЁ ГОТОВО! Плейлист успешно опубликован на GitHub.")
        print(f"🌐 Твоя прямая ссылка для вставки в плеер или бота:\n\n{final_link}")
        print("=" * 60 + "\n")
    else:
        print(f"❌ Ошибка при отправке на GitHub.\nДетали:\n{err}")


if __name__ == "__main__":
    main()