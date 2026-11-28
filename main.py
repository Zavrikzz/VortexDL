import flet as ft
import threading
import time
import multiprocessing
import imageio_ffmpeg
import yt
import way
import system as sys_info
import cuc


def main(page: ft.Page):
    page.title = "Flet App"
    page.theme_mode = ft.ThemeMode.DARK

    link_download = ft.FilledButton("В настройки", on_click=lambda _: page.go("/settings"))
    url_vidio = ft.TextField(width=300, label="Вставьте ссылку на видео")
    progress_bar = ft.ProgressBar(width=300, visible=False, color="blue")
    re = ft.Text("")
    system = sys_info.system
    login_process = None
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def on_close(e):
        nonlocal login_process
        if login_process and login_process.is_alive():
            login_process.terminate()

    page.on_close = on_close

    def post(e):
        path = way.get_path(system, page)
        url = url_vidio.value
        yt.start_download(url, path, progress_bar, re, e.control, ffmpeg_exe=ffmpeg_exe)
        page.update()

    def Generate_cookies(e):
        cuc.warm_up()

    def logan(e):
        if system == "Windows":
            import login
            e.control.disabled = True
            page.update()

            nonlocal login_process
            coords = {'x': int(page.window.left) + 50, 'y': int(page.window.top) + 50}

            login_process = multiprocessing.Process(
                target=login.start_login_process,
                args=(coords,)
            )
            login_process.start()

            def monitor():
                login_process.join()
                res = login_process.exitcode

                if res == 0:
                    print("Main.py узнал: Вход выполнен!")
                else:
                    print("Main.py узнал: Окно закрыто без входа.")

                e.control.disabled = False
                page.update()

            threading.Thread(target=monitor, daemon=True).start()

    def home_view():
        return ft.View(
            route="/",
            appbar=ft.AppBar(title=ft.Text("Главная"), actions=[link_download], bgcolor="surfaceVariant"),
            controls=[
                ft.Column([
                    url_vidio,
                    progress_bar,
                    re,
                    ft.FilledButton("Отправить", on_click=post),
                ])
            ]
        )

    def settings_view():
        return ft.View(
            route="/settings",
            appbar=ft.AppBar(title=ft.Text("Настройки"), bgcolor="surfaceVariant"),
            controls=[
                ft.Text("Настройки приложения"),
                ft.FilledButton("Вход в акаунт", on_click=logan, disabled=True),
                ft.Text("в разроботки "),
                ft.FilledButton("сгенерировать Cookies", on_click=Generate_cookies),
                ft.FilledButton("Назад на главную", on_click=lambda _: page.go("/")),
            ]
        )

    def log_in_to_google_view():
        return ft.View(
            route="/log_in_to_google",
            appbar=ft.AppBar(title=ft.Text("Вход в Google"), bgcolor="surfaceVariant"),
            controls=[
                ft.Text("Настройки входа"),
                ft.FilledButton("Назад на главную", on_click=lambda _: page.go("/"))
            ]
        )

    router = {
        "/": home_view,
        "/settings": settings_view,
        "/log_in_to_google": log_in_to_google_view
    }

    def route_change(e):
        page.views.clear()
        view_builder = router.get(page.route)
        if view_builder:
            page.views.append(view_builder())
        page.update()

    page.on_route_change = route_change
    route_change(None)

    if page.platform == ft.PagePlatform.ANDROID:
        def ask_perm():
            time.sleep(1)
            page.request_permission(ft.PermissionType.WRITE_EXTERNAL_STORAGE)
            page.request_permission(ft.PermissionType.READ_EXTERNAL_STORAGE)

        threading.Thread(target=ask_perm, daemon=True).start()


if __name__ == "__main__":
    ft.app(target=main)