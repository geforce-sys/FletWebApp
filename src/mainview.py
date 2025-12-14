import flet as ft
import sqlite3
import os

DB_FILE = "customers.db"


# --- データベース初期化 ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT
        )
    """)
    conn.commit()
    conn.close()

# --- データ取得 ---
def get_customers():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, phone FROM customers ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

# --- データ追加 ---
def add_customer(name, email, phone):
    # テーブルを初期化 （存在しない場合はテーブル作成）
    init_db()
    try:
        conn = sqlite3.connect(DB_FILE)
        # カーソルオブジェクトを作成
        cur = conn.cursor()
        # 顧客の登録データを挿入
        cur.execute("INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)",(name, email, phone))
        conn.commit()
        conn.close()
        return True, "登録成功"
    except sqlite3.IntegrityError:
        return False, "メールアドレスが重複しています"

# --- データ削除 ---
def delete_customer(customer_id):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM customers WHERE id=?", (customer_id,))
    conn.commit()
    conn.close()

# --- Flet UI ---
def mainview(page: ft.Page):
    page.title = "顧客管理簿"
    page.scroll = "auto"
    page.theme_mode = ft.ThemeMode.LIGHT

    name_field = ft.TextField(label="氏名", width=200)
    email_field = ft.TextField(label="メール", width=250)
    phone_field = ft.TextField(label="電話番号", width=200)

    message = ft.Text(color="red")

    # 顧客一覧表示用
    customer_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("氏名")),
            ft.DataColumn(ft.Text("メール")),
            ft.DataColumn(ft.Text("電話番号")),
            ft.DataColumn(ft.Text("操作")),
        ],
        rows=[]
    )

    def load_customers():
        customer_table.rows.clear()
        for cid, name, email, phone in get_customers():
            customer_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(cid))),
                        ft.DataCell(ft.Text(name)),
                        ft.DataCell(ft.Text(email)),
                        ft.DataCell(ft.Text(phone or "")),
                        ft.DataCell(
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color="red",
                                on_click=lambda e, cid=cid: on_delete(cid)
                            )
                        ),
                    ]
                )
            )
        page.update()

    def on_add(e):
        if not name_field.value.strip() or not email_field.value.strip():
            message.value = "氏名とメールは必須です"
            page.update()
            return
        ok, msg = add_customer(name_field.value.strip(),email_field.value.strip(),phone_field.value.strip())
        message.value = msg
        if ok:
            name_field.value = ""
            email_field.value = ""
            phone_field.value = ""
            load_customers()
        page.update()

    def on_delete(cid):
        delete_customer(cid)
        load_customers()

    # UI レイアウト
    page.add(
        ft.Text("顧客管理簿", size=24, weight="bold"),
        ft.Row([name_field, email_field, phone_field, ft.ElevatedButton("追加", on_click=on_add)]),
        message,
        customer_table
    )

    load_customers()


# Webアプリとして起動
if __name__ == "__main__":
    ft.app(target=login_view, view=ft.WEB_BROWSER)