import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "cinema.db"


def init_app_tables():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS catalog_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_title TEXT NOT NULL,
            genre TEXT NOT NULL,
            hall TEXT NOT NULL,
            start_time TEXT NOT NULL,
            price REAL NOT NULL,
            available_seats INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_login TEXT NOT NULL,
            items_summary TEXT NOT NULL,
            total_price REAL NOT NULL,
            status TEXT NOT NULL
        )
    """)

    users = [
        ("admin", "admin123", "admin"),
        ("manager", "manager123", "manager"),
        ("user", "user123", "user"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO users (login, password, role) VALUES (?, ?, ?)",
        users,
    )

    cur.execute("SELECT COUNT(*) FROM catalog_sessions")
    if cur.fetchone()[0] == 0:
        sessions = [
            ("Дюна: Часть вторая", "Фантастика", "Зал 1 (IMAX)", "15.12.2026 19:00", 650.0, 40),
            ("Головоломка 2", "Мультфильм", "Зал 3 (Стандарт)", "16.12.2026 14:30", 400.0, 25),
            ("Оппенгеймер", "Драма", "Зал 2 (VIP)", "16.12.2026 21:00", 1200.0, 12),
            ("Интерстеллар", "Фантастика", "Зал 1 (IMAX)", "17.12.2026 18:00", 700.0, 30),
        ]
        cur.executemany(
            """
            INSERT INTO catalog_sessions
            (movie_title, genre, hall, start_time, price, available_seats)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sessions,
        )

    conn.commit()
    conn.close()


def authenticate_user(login: str, password: str, db_path=DB_NAME):
    if not login.strip() or not password.strip():
        raise ValueError("Логин и пароль не могут быть пустыми!")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, login, role FROM users WHERE login = ? AND password = ?",
        (login, password),
    )
    user = cur.fetchone()
    conn.close()
    return user


def validate_cart_addition(requested_qty: int, available_seats: int):
    if requested_qty <= 0:
        raise ValueError("Количество билетов должно быть больше нуля!")
    if requested_qty > available_seats:
        raise ValueError(f"Недостаточно мест! Доступно только: {available_seats}")
    return True


def update_session_data(session_id: int, new_price: float, new_seats: int, db_path=DB_NAME):
    if new_price <= 0 or new_seats < 0:
        raise ValueError("Цена должна быть > 0, а количество мест >= 0!")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "UPDATE catalog_sessions SET price = ?, available_seats = ? WHERE id = ?",
        (new_price, new_seats, session_id),
    )
    conn.commit()
    conn.close()
class CinemaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("КиноМир — Информационная система")
        self.geometry("880x540")
        self.current_user = None
        self.cart = []
        self.show_login_window()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login_window(self):
        self.clear_window()
        frame = ttk.Frame(self, padding=30)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(frame, text="Вход в систему «КиноМир»", font=("Arial", 16, "bold")).pack(pady=10)

        ttk.Label(frame, text="Логин:").pack(anchor="w")
        login_entry = ttk.Entry(frame, width=30)
        login_entry.pack(pady=5)

        ttk.Label(frame, text="Пароль:").pack(anchor="w")
        pass_entry = ttk.Entry(frame, width=30, show="*")
        pass_entry.pack(pady=5)

        def on_login():
            try:
                user = authenticate_user(login_entry.get(), pass_entry.get())
                if user:
                    self.current_user = {"id": user[0], "login": user[1], "role": user[2]}
                    self.cart = []
                    self.show_main_window()
                else:
                    messagebox.showerror("Ошибка авторизации", "Неверный логин или пароль!")
            except Exception as e:
                messagebox.showwarning("Предупреждение", str(e))

        ttk.Button(frame, text="Войти", command=on_login, width=25).pack(pady=15)
        ttk.Label(
            frame,
            text="Демо-доступ:\nadmin / admin123\nmanager / manager123\nuser / user123",
            foreground="gray",
        ).pack()

    def show_main_window(self):
        self.clear_window()
        role = self.current_user["role"]

        top_bar = ttk.Frame(self, padding=10)
        top_bar.pack(fill="x")
        ttk.Label(
            top_bar,
            text=f"Пользователь: {self.current_user['login']} (Роль: {role})",
            font=("Arial", 11, "bold"),
        ).pack(side="left")

        ttk.Button(top_bar, text="Выйти", command=self.show_login_window).pack(side="right", padx=5)
        if role == "user":
            ttk.Button(
                top_bar,
                text=f"Корзина ({sum(i['qty'] for i in self.cart)})",
                command=self.show_cart_window,
            ).pack(side="right", padx=5)
        if role in ("admin", "manager"):
            ttk.Button(
                top_bar, text="Управление заказами", command=self.show_orders_window
            ).pack(side="right", padx=5)
        if role == "admin":
            ttk.Button(
                top_bar, text="+ Добавить сеанс", command=self.show_add_session_window
            ).pack(side="right", padx=5)

        filter_bar = ttk.LabelFrame(
            self, text="Поиск, фильтрация и сортировка сеансов", padding=10
        )
        filter_bar.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_bar, text="Поиск фильма:").pack(side="left")
        search_var = tk.StringVar()
        ttk.Entry(filter_bar, textvariable=search_var, width=20).pack(side="left", padx=5)

        ttk.Label(filter_bar, text="Жанр:").pack(side="left", padx=(10, 0))
        genre_var = tk.StringVar(value="Все")
        ttk.Combobox(
            filter_bar,
            textvariable=genre_var,
            values=["Все", "Фантастика", "Мультфильм", "Драма"],
            state="readonly",
            width=14,
        ).pack(side="left", padx=5)

        ttk.Label(filter_bar, text="Сортировка по цене:").pack(side="left", padx=(10, 0))
        sort_var = tk.StringVar(value="Без сортировки")
        ttk.Combobox(
            filter_bar,
            textvariable=sort_var,
            values=["Без сортировки", "По возрастанию", "По убыванию"],
            state="readonly",
            width=16,
        ).pack(side="left", padx=5)

        cols = ("id", "title", "genre", "hall", "time", "price", "seats")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        headers = ["ID", "Фильм", "Жанр", "Зал", "Время", "Цена (₽)", "Свободно мест"]
        widths = [40, 190, 110, 130, 140, 90, 110]
        for c, h, w in zip(cols, headers, widths):
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=10, pady=5)

        def load_table():
            for row in tree.get_children():
                tree.delete(row)
            query = "SELECT * FROM catalog_sessions WHERE movie_title LIKE ?"
            params = [f"%{search_var.get().strip()}%"]
            if genre_var.get() != "Все":
                query += " AND genre = ?"
                params.append(genre_var.get())
            if sort_var.get() == "По возрастанию":
                query += " ORDER BY price ASC"
            elif sort_var.get() == "По убыванию":
                query += " ORDER BY price DESC"

            conn = sqlite3.connect(DB_NAME)
            for row in conn.execute(query, params).fetchall():
                tree.insert("", "end", values=row)
            conn.close()

        ttk.Button(filter_bar, text="Применить", command=load_table).pack(side="left", padx=10)
        load_table()

        action_bar = ttk.Frame(self, padding=10)
        action_bar.pack(fill="x")

        if role == "user":
            ttk.Label(action_bar, text="Кол-во билетов:").pack(side="left")
            qty_entry = ttk.Entry(action_bar, width=8)
            qty_entry.insert(0, "1")
            qty_entry.pack(side="left", padx=5)

            
            
            
            def add_to_cart():
                selected = tree.focus()
                if not selected:
                    messagebox.showwarning("Внимание", "Сначала выберите сеанс в таблице!")
                    return
                vals = tree.item(selected)["values"]
                try:
                    qty = int(qty_entry.get())
                    validate_cart_addition(qty, int(vals[6]))
                    self.cart.append(
                        {"id": vals[0], "title": vals[1], "qty": qty, "price": float(vals[5])}
                    )
                    messagebox.showinfo("Успех", f"Добавлено в корзину: {vals[1]} ({qty} шт.)")
                    self.show_main_window()
                except ValueError as e:
                    messagebox.showerror("Ошибка ввода", f"Некорректные данные: {e}")

            ttk.Button(action_bar, text="Добавить в корзину", command=add_to_cart).pack(
                side="left", padx=10
            )

        if role == "admin":
            ttk.Label(action_bar, text="Новая цена:").pack(side="left")
            price_entry = ttk.Entry(action_bar, width=10)
            price_entry.pack(side="left", padx=5)

            ttk.Label(action_bar, text="Новое кол-во мест:").pack(side="left")
            seats_entry = ttk.Entry(action_bar, width=10)
            seats_entry.pack(side="left", padx=5)

            def on_update_session():
                selected = tree.focus()
                if not selected:
                    messagebox.showwarning("Внимание", "Выберите сеанс для редактирования!")
                    return
                vals = tree.item(selected)["values"]
                try:
                    new_p = float(price_entry.get())
                    new_s = int(seats_entry.get())
                    if not messagebox.askyesno(
                        "Подтверждение", f"Изменить параметры сеанса «{vals[1]}»?"
                    ):
                        return
                    update_session_data(vals[0], new_p, new_s)
                    messagebox.showinfo("Готово", "Данные сеанса обновлены!")
                    load_table()
                except ValueError as e:
                    messagebox.showerror(
                        "Ошибка обработки", f"Проверьте правильность чисел!\nПодробности: {e}"
                    )

            ttk.Button(
                action_bar, text="Обновить товар (сеанс)", command=on_update_session
            ).pack(side="left", padx=10)

    def show_cart_window(self):
        self.clear_window()
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Ваша корзина билетов", font=("Arial", 14, "bold")).pack(
            anchor="w", pady=10
        )
        total = sum(item["qty"] * item["price"] for item in self.cart)

        for item in self.cart:
            ttk.Label(
                frame,
                text=f"• {item['title']} — {item['qty']} билет(а) x {item['price']} ₽ = {item['qty'] * item['price']} ₽",
            ).pack(anchor="w", pady=2)

        ttk.Label(frame, text=f"\nИтого к оплате: {total} ₽", font=("Arial", 12, "bold")).pack(
            anchor="w", pady=10
        )

        def checkout():
            if not self.cart:
                messagebox.showerror("Ошибка", "Корзина пуста! Невозможно оформить пустой заказ.")
                return
            if not messagebox.askyesno("Подтверждение заказа", f"Оформить заказ на сумму {total} ₽?"):
                return
            summary = "; ".join(f"{i['title']} ({i['qty']} шт.)" for i in self.cart)
            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO app_orders (user_login, items_summary, total_price, status) VALUES (?, ?, ?, ?)",
                (self.current_user["login"], summary, total, "Новый"),
            )
            for i in self.cart:
                cur.execute(
                    "UPDATE catalog_sessions SET available_seats = available_seats - ? WHERE id = ?",
                    (i["qty"], i["id"]),
                )
            conn.commit()
            conn.close()
            self.cart = []
            messagebox.showinfo("Заказ оформлен", "Билеты успешно забронированы!")
            self.show_main_window()

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(anchor="w", pady=15)
        ttk.Button(btn_frame, text="Оформить заказ", command=checkout).pack(side="left", padx=5)
        ttk.Button(
            btn_frame,
            text="Очистить корзину",
            command=lambda: [self.cart.clear(), self.show_cart_window()],
        ).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="← Назад к афише", command=self.show_main_window).pack(
            side="left", padx=5
        )

    def show_add_session_window(self):
        self.clear_window()
        frame = ttk.Frame(self, padding=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(frame, text="Добавление нового сеанса", font=("Arial", 14, "bold")).pack(pady=10)
        fields = {}
        for label_text, key in [
            ("Название фильма:", "title"),
            ("Жанр:", "genre"),
            ("Зал:", "hall"),
            ("Время сеанса:", "time"),
            ("Цена билета (₽):", "price"),
            ("Количество мест:", "seats"),
        ]:
            ttk.Label(frame, text=label_text).pack(anchor="w")
            ent = ttk.Entry(frame, width=35)
            ent.pack(pady=3)
            fields[key] = ent

        def save_session():
            try:
                title = fields["title"].get().strip()
                genre = fields["genre"].get().strip()
                hall = fields["hall"].get().strip()
                stime = fields["time"].get().strip()
                price = float(fields["price"].get())
                seats = int(fields["seats"].get())
                if not all([title, genre, hall, stime]) or price <= 0 or seats <= 0:
                    raise ValueError("Заполните все поля корректными значениями!")
                conn = sqlite3.connect(DB_NAME)
                conn.execute(
                    "INSERT INTO catalog_sessions (movie_title, genre, hall, start_time, price, available_seats) VALUES (?, ?, ?, ?, ?, ?)",
                    (title, genre, hall, stime, price, seats),
                )
                conn.commit()
                conn.close()
                messagebox.showinfo("Успех", "Новый сеанс добавлен в каталог!")
                self.show_main_window()
            except ValueError as e:
                messagebox.showerror("Ошибка ввода", str(e))

        ttk.Button(frame, text="Сохранить", command=save_session).pack(pady=10)
        ttk.Button(frame, text="← Назад", command=self.show_main_window).pack()

   
   
    def show_orders_window(self):
        self.clear_window()
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Заказы пользователей", font=("Arial", 14, "bold")).pack(
            anchor="w", pady=5
        )
        cols = ("id", "user", "items", "total", "status")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
        widths = (50, 120, 360, 100, 130)
        headers = ("ID", "Клиент", "Состав заказа", "Сумма (₽)", "Статус")
        for c, h, w in zip(cols, headers, widths):


            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)

        def load_orders():
            for r in tree.get_children():
                tree.delete(r)
            conn = sqlite3.connect(DB_NAME)
            for row in conn.execute("SELECT * FROM app_orders").fetchall():
                tree.insert("", "end", values=row)
            conn.close()

        load_orders()

        ctrl = ttk.Frame(frame)
        ctrl.pack(fill="x", pady=5)
        status_var = tk.StringVar(value="Подтверждён")
        ttk.Combobox(
            ctrl,
            textvariable=status_var,
            values=["Новый", "Подтверждён", "Оплачен", "Отменён"],
            state="readonly",
            width=18,
        ).pack(side="left", padx=5)

        def change_status():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Внимание", "Выберите заказ из списка!")
                return
            order_id = tree.item(selected)["values"][0]
            if not messagebox.askyesno(
                "Неотвратимая операция", f"Изменить статус заказа №{order_id} на «{status_var.get()}»?"
            ):
                return
            conn = sqlite3.connect(DB_NAME)
            conn.execute("UPDATE app_orders SET status = ? WHERE id = ?", (status_var.get(), order_id))
            conn.commit()
            conn.close()
            load_orders()

        ttk.Button(ctrl, text="Изменить статус заказа", command=change_status).pack(
            side="left", padx=5
        )
        ttk.Button(ctrl, text="← Назад к афише", command=self.show_main_window).pack(side="right")


if __name__ == "__main__":
    init_app_tables()
    app = CinemaApp()
    app.mainloop()
