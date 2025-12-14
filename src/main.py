import flet as ft
import mainview
import os

def get_env_variable(key: str, default: str = None) -> str:
    """
    Render などの環境変数から値を取得する。
    存在しない場合は default を返す。
    """
    value = os.getenv(key, default)
    if value is None:
        raise EnvironmentError(f"render環境変数 '{key}' が設定されていません。")
    return value

def login_view(page: ft.Page):
    page.title = "Flet 簡易認証 Webアプリ"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # 入力フィールド
    username = ft.TextField(label="ユーザー名", width=250, autofocus=True)
    password = ft.TextField(label="パスワード", password=True, can_reveal_password=True, width=250)
    message = ft.Text(value="", color="red")

    def login_click(e):
        user = username.value.strip()
        pwd = password.value.strip()

        # 入力チェック
        if not user or not pwd:
            message.value = "ユーザー名とパスワードを入力してください"
            page.update()
            return

        # 認証処理
        if user == secret_username and secret_password == pwd:
            page.clean()  # ログイン成功時に画面をクリア
            #メインビュー表示
            show_main_view(user)
        else:
            message.value = "ユーザー名またはパスワードが間違っています"
            page.update()

    def show_main_view(username):
        """ログイン後の画面を表示"""
        page.controls.clear()

        def logout_click(e):
            #ログアウトされたらログイン画面に戻る
            login_view()

        mainview.mainview(page)  # mainview.pyのmainview関数を呼び出し
        page.update()

    # ログインフォーム
    login_button = ft.ElevatedButton(text="ログイン", on_click=login_click)

    page.add(
        ft.Column(
            [
                ft.Text("ログイン画面", size=20, weight=ft.FontWeight.BOLD),
                username,
                password,
                login_button,
                message
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
    )

# Webアプリとして起動
if __name__ == "__main__":
    try:
        # 例: Render のダッシュボードで "PASSWORD" "USERNAME" を設定している場合
        secret_password = get_env_variable("PASSWORD")
        secret_username = get_env_variable("USERNAME")
        print("renderの環境変数から認証情報を取得しました。")
    except EnvironmentError as e:
        print(f"エラー: {e}")

    # Flet アプリケーションの起動    
    ft.app(target=login_view, view=ft.WEB_BROWSER)
