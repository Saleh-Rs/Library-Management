import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


# ---------------- Database ----------------

def create_database():
    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            available INTEGER DEFAULT 1
        )
    """)

    connection.commit()
    connection.close()


# ---------------- Add Book ----------------

def add_book():
    title = title_entry.get()
    author = author_entry.get()
    year = year_entry.get()

    if title == "" or author == "" or year == "":
        messagebox.showerror("Error", ".لطفا تمام فیلد ها را پر کنید")
        return

    if author.isdigit():
        messagebox.showerror("Error", ".نام نویسنده نمیتواند عدد باشد")
        return

    try:
        year = int(year)
    except ValueError:
        messagebox.showerror("Error", ".سال باید به عدد باشد")
        return

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO books (title, author, year)
        VALUES (?, ?, ?)
    """, (title, author, year))

    connection.commit()
    connection.close()

    clear_entries()
    show_books()
    update_statistics()

    messagebox.showinfo(
        "Success", "!کتاب با موفقیت افزوده شد")

# ---------------- Show Books ----------------


def show_books():
    for item in books_table.get_children():
        books_table.delete(item)

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, author, year, available
        FROM books
    """)

    books = cursor.fetchall()

    connection.close()

    for book in books:
        status = ("در دسترس"
                  if book[4] == 1
                  else "قرض داده شده")

        books_table.insert(
            "",
            tk.END,
            values=(
                book[0],
                book[1],
                book[2],
                book[3],
                status
            )
        )


# ---------------- Search Books ----------------

def search_books(event=None):

    search_text = search_entry.get().strip()

    if search_text == "...جستجو":
        return

    for item in books_table.get_children():
        books_table.delete(item)

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, author, year, available
        FROM books
        WHERE title LIKE ?
        OR author LIKE ?
        OR year LIKE ?
    """, (
        f"%{search_text}%",
        f"%{search_text}%",
        f"%{search_text}%"
    ))

    books = cursor.fetchall()

    connection.close()

    for book in books:

        status = ("در دسترس"
                  if book[4] == 1
                  else "قرض داده شده")

        books_table.insert(
            "",
            tk.END,
            values=(
                book[0],
                book[1],
                book[2],
                book[3],
                status
            )
        )


# ---------------- Select Book ----------------

def select_book(event):

    selected_item = books_table.selection()

    if not selected_item:
        return

    selected_book = books_table.item(
        selected_item
    )

    values = selected_book["values"]

    title_entry.delete(0, tk.END)
    title_entry.insert(0, values[1])

    author_entry.delete(0, tk.END)
    author_entry.insert(0, values[2])

    year_entry.delete(0, tk.END)
    year_entry.insert(0, values[3])


# ---------------- Update Book ----------------

def update_book():

    selected_item = books_table.selection()

    if not selected_item:
        messagebox.showerror(
            "Error", ".لطفا یک کتاب را انتخاب کنید")
        return

    title = title_entry.get()
    author = author_entry.get()
    year = year_entry.get()

    if title == "" or author == "" or year == "":
        messagebox.showerror(
            "Error", ".لطفا تمام فیلد ها را پر کنید")
        return

    if author.isdigit():
        messagebox.showerror(
            "Error", ".نام نویسنده نمیتواند عدد باشد")
        return

    try:
        year = int(year)
    except ValueError:
        messagebox.showerror(
            "Error", ".سال باید به عدد باشد")
        return

    selected_book = books_table.item(
        selected_item
    )

    book_id = selected_book["values"][0]

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE books
        SET title = ?, author = ?, year = ?
        WHERE id = ?
    """, (title, author, year, book_id))

    connection.commit()
    connection.close()

    clear_entries()
    show_books()
    update_statistics()

    messagebox.showinfo(
        "Success", "!کتاب با موفقیت آپدیت شد"
    )


# ---------------- Delete Book ----------------

def delete_book():

    selected_item = books_table.selection()

    if not selected_item:
        messagebox.showerror(
            "Error", ".لطفا یک کتاب را انتخاب کنید")
        return

    selected_book = books_table.item(
        selected_item)

    book_id = selected_book["values"][0]

    answer = messagebox.askyesno(
        "Delete Book",
        "آیا از حذف این کتاب اطمینان دارید؟")

    if not answer:
        return

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,))

    connection.commit()
    connection.close()

    clear_entries()
    show_books()
    update_statistics()

    messagebox.showinfo(
        "Success",
        "!کتاب با موفقیت حذف شد")


# ---------------- Borrow Book ----------------

def borrow_book():

    selected_item = books_table.selection()

    if not selected_item:
        messagebox.showerror(
            "Error",
            ".لطفا یک کتاب را انتخاب کنید")
        return

    selected_book = books_table.item(
        selected_item)

    values = selected_book["values"]

    book_id = values[0]
    status = values[4]

    if status == "Borrowed":
        messagebox.showerror(
            "Error",
            ".این کتاب قرض گرفته شده"
        )
        return

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE books
        SET available = 0
        WHERE id = ?
    """, (book_id,))

    connection.commit()
    connection.close()

    show_books()
    update_statistics()

    messagebox.showinfo(
        "Success",
        "!کتاب با موفقیت قرض داده شد")


# ---------------- Return Book ----------------

def return_book():

    selected_item = books_table.selection()

    if not selected_item:
        messagebox.showerror(
            "Error",
            ".لطفا یک کتاب را انتخاب کنید")
        return

    selected_book = books_table.item(
        selected_item
    )

    values = selected_book["values"]

    book_id = values[0]
    status = values[4]

    if status == "Available":
        messagebox.showerror(
            "Error",
            ".این کتاب در دسترس است")
        return

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE books
        SET available = 1
        WHERE id = ?
    """, (book_id,))

    connection.commit()
    connection.close()
    show_books()
    update_statistics()

    messagebox.showinfo(
        "Success",
        "!کتاب با موفقیت برگردانده شد")


# ---------------- Statistics ----------------

def update_statistics():

    connection = sqlite3.connect("library.db")
    cursor = connection.cursor()

    # Total books
    cursor.execute("""
        SELECT COUNT(*)
        FROM books
    """)

    total_books = cursor.fetchone()[0]

    # Available books
    cursor.execute("""
        SELECT COUNT(*)
        FROM books
        WHERE available = 1
    """)

    available_books = cursor.fetchone()[0]

    # Borrowed books
    cursor.execute("""
        SELECT COUNT(*)
        FROM books
        WHERE available = 0
    """)

    borrowed_books = cursor.fetchone()[0]

    connection.close()

    total_label.config(text=f"تعداد کل کتاب ها : {total_books}")

    available_label.config(text=f"تعداد کتاب های موجود : {available_books}")

    borrowed_label.config(
        text=f"تعداد کتاب های قرض داده شده : {borrowed_books}")


# ---------------- Clear Entries ----------------

def clear_entries():
    title_entry.delete(0, tk.END)
    author_entry.delete(0, tk.END)
    year_entry.delete(0, tk.END)

# ---------------- for search entry ----------------


def search_focus_in(event):
    if search_entry.get() == "...جستجو":
        search_entry.delete(0, tk.END)
        search_entry.config(fg="black", justify='center')


def search_focus_out(event):
    if search_entry.get() == "":
        search_entry.insert(0, "...جستجو")
        search_entry.config(fg="gray", justify='right')


# ---------------- Main Window ----------------

window = tk.Tk()
window.title("Library Management")
window.geometry("850x800+500+120")
window.resizable(False, False)
window.config(bg="#ffbcbc")


# ---------------- Head Label ----------------
label = tk.Label(window, bg="#6b3737")
label.place(width=850, height=70)

text_head = tk.Label(window, text='سیستم مدیریت کتابخانه',
                     bg='#6b3737', fg="#ffcaca", font=('', 32, 'bold'))
text_head.place(x=260, y=5)


# ---------------- Title ----------------

title_label = tk.Label(window, text=" : نام کتاب",
                       bg='#ffbcbc', font=('', 18))

title_label.place(x=720, y=90)

title_entry = tk.Entry(window, width=20, font=('', 18), justify='center')

title_entry.place(x=430, y=90)


# ---------------- Author ----------------

author_label = tk.Label(window, text=" : نویسنده",
                        bg='#ffbcbc', font=('', 18))

author_label.place(x=720, y=130)

author_entry = tk.Entry(window, width=20, font=('', 18), justify='center')

author_entry.place(x=430, y=130)


# ---------------- Year ----------------

year_label = tk.Label(window, text=" : سال انتشار",
                      bg='#ffbcbc', font=('', 18))

year_label.place(x=720, y=170)

year_entry = tk.Entry(window, width=20, font=('', 18), justify='center')

year_entry.place(x=430, y=170)


# ---------------- Main Buttons ----------------

add_button = tk.Button(
    window, text="افزودن کتاب", bg='#6b3737', bd=2,
    fg='white', font=('', 17), command=add_book)

add_button.place(x=440, y=240)

update_button = tk.Button(
    window, text="آپدیت کتاب", bg='#6b3737', bd=2,
    fg='white', font=('', 17), command=update_book)

update_button.place(x=570, y=240)


delete_button = tk.Button(
    window, text="حذف کتاب", bg='#6b3737', bd=2,
    fg='white', font=('', 17), command=delete_book)

delete_button.place(x=690, y=240)


# ---------------- Search ----------------

search_entry = tk.Entry(window, width=21, fg="gray",
                        font=('', 18), justify='right')

search_entry.place(x=61, y=300)

search_entry.insert(0, "...جستجو")

search_entry.bind("<FocusIn>", search_focus_in)

search_entry.bind("<FocusOut>", search_focus_out)

search_entry.bind("<KeyRelease>", search_books)
# ---------------- Statistics ----------------

total_label = tk.Label(
    window,
    text="", font=("", 20, 'bold'),
    bg='#ffbcbc', fg='#6b3737')

total_label.place(x=55, y=100)

available_label = tk.Label(
    window,
    text="", font=("", 20, 'bold'),
    bg='#ffbcbc', fg='#6b3737')

available_label.place(x=55, y=155)

borrowed_label = tk.Label(
    window,
    text="", font=("", 20, 'bold'),
    bg='#ffbcbc', fg='#6b3737')

borrowed_label.place(x=55, y=210)

# ------------- Style of table -------------

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#6b3737", rowheight=36,
    fieldbackground="white", font=("", 17))

style.configure(
    "Treeview.Heading", background="#6b3737",
    foreground="white", font=("", 18, "bold"))

style.map(
    "Treeview",
    background=[("selected", "#ffbcbc")],
    foreground=[("selected", "black")])


# ---------------- Books Table ----------------

columns = ("ID", "Title", "Author", "Year", "Status")

books_table = ttk.Treeview(
    window, columns=columns, show="headings", height=10)


books_table.heading("ID", text="ID")

books_table.heading("Title", text="نام کتاب")

books_table.heading("Author", text="نویسنده")

books_table.heading("Year", text="سال انتشار")

books_table.heading("Status", text="وضعیت")


books_table.column("ID", width=60, anchor="center")

books_table.column("Title", width=205, anchor="center")

books_table.column("Author", width=210, anchor="center")

books_table.column("Year", width=115, anchor="center")

books_table.column("Status", width=130, anchor="center")

books_table.place(x=60, y=331)

# ------------- Scrollbar -------------

scrollbar = ttk.Scrollbar(window, orient="vertical", command=books_table.yview)

books_table.configure(yscrollcommand=scrollbar.set)

scrollbar.place(x=780, y=331, height=404)


# ---------------- Select Book ----------------

books_table.bind("<ButtonRelease-1>", select_book)

# ---------- Borrow / Return Buttons ----------

borrow_button = tk.Button(
    window, bg='#6b3737', bd=2, fg='white', font=('', 17),
    text="قرض داده شد", command=borrow_book)

borrow_button.place(x=280, y=745)

return_button = tk.Button(
    window, bg='#6b3737', bd=2, fg='white', font=('', 17),
    text="پس گرفته شد", command=return_book)

return_button.place(x=450, y=745)

# ---------------- Start Application ----------------

create_database()
show_books()
update_statistics()
window.mainloop()
