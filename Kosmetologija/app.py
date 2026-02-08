import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
import os

db_path = os.path.join(os.getcwd(), "Kosmetologija.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS klienti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vards TEXT NOT NULL,
    uzvards TEXT NOT NULL,
    talrunis TEXT NOT NULL UNIQUE
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS proceduras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    veids TEXT NOT NULL UNIQUE
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS vizites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    klienta_id INTEGER NOT NULL,
    procedura_id INTEGER NOT NULL,
    datums TEXT NOT NULL,
    FOREIGN KEY (klienta_id) REFERENCES klienti(id),
    FOREIGN KEY (procedura_id) REFERENCES proceduras(id)
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS produkti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nosaukums TEXT NOT NULL,
    pievienots TEXT NOT NULL,
    cena REAL NOT NULL
)""")
conn.commit()

window = tk.Tk()
window.title("Kosmetoloģijas salona lietotne")
window.geometry("520x600")
window.configure(bg="#F7EFEA")

style = ttk.Style()
style.theme_use("default")
style.configure("TLabel", background="#F7EFEA", foreground="#5A4A42", font=("Segoe UI", 10))
style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#C48B9F")
style.configure("TEntry", font=("Segoe UI", 10), padding=6)
style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8,
                background="#C48B9F", foreground="#5A4A42")
style.map("TButton", background=[("active", "#D9A6B5")])

ttk.Label(window, text="🌸 Kosmetoloģijas klientu pieraksts", style="Title.TLabel").pack(pady=15)

card = tk.Frame(window, bg="#FFF8F5")
card.pack(padx=20, pady=10, fill="both", expand=True)

def label(text):
    ttk.Label(card, text=text, background="#FFF8F5").pack(anchor="w", padx=20, pady=(12, 4))

def entry(var):
    ttk.Entry(card, textvariable=var, width=40).pack(anchor="w", padx=20)

label("Klienta vārds")
name_var = tk.StringVar()
entry(name_var)

label("Klienta uzvārds")
surname_var = tk.StringVar()
entry(surname_var)

label("Tālrunis")
phone_var = tk.StringVar()
entry(phone_var)

label("Procedūras veids")
procedure_var = tk.StringVar()
proc_frame = tk.Frame(card, bg="#FFF8F5")
proc_frame.pack(anchor="w", padx=20)
procedures_list = ["Sejas tīrīšana", "Pīlings", "Masāža", "Kopšana"]
for p in procedures_list:
    ttk.Radiobutton(proc_frame, text=p, variable=procedure_var, value=p).pack(side="left", padx=5)

label("Vizītes datums (DD.MM.GGGG)")
date_var = tk.StringVar()
entry(date_var)

def validate_inputs():
    if not all([name_var.get(), surname_var.get(), phone_var.get(), procedure_var.get(), date_var.get()]):
        messagebox.showerror("Kļūda", "Lūdzu aizpildiet visus laukus")
        return False

    if not name_var.get().isalpha():
        messagebox.showerror("Kļūda", "Vārds var saturēt tikai burtus")
        return False
    if not surname_var.get().isalpha():
        messagebox.showerror("Kļūda", "Uzvārds var saturēt tikai burtus")
        return False
    if not phone_var.get().isdigit():
        messagebox.showerror("Kļūda", "Tālrunis var saturēt tikai ciparus")
        return False
    if not re.match(r"^\d{2}\.\d{2}\.\d{4}$", date_var.get()):
        messagebox.showerror("Kļūda", "Datuma formāts jābūt DD.MM.GGGG")
        return False

    return True

def save_visit():
    if not validate_inputs():
        return

    try:
        cursor.execute("SELECT id FROM klienti WHERE talrunis=?", (phone_var.get(),))
        klient = cursor.fetchone()
        if klient:
            klienta_id = klient[0]
        else:
            cursor.execute("INSERT INTO klienti (vards, uzvards, talrunis) VALUES (?, ?, ?)",
                           (name_var.get(), surname_var.get(), phone_var.get()))
            klienta_id = cursor.lastrowid

        cursor.execute("SELECT id FROM proceduras WHERE veids=?", (procedure_var.get(),))
        proc = cursor.fetchone()
        if proc:
            procedura_id = proc[0]
        else:
            cursor.execute("INSERT INTO proceduras (veids) VALUES (?)", (procedure_var.get(),))
            procedura_id = cursor.lastrowid

        cursor.execute("INSERT INTO vizites (klienta_id, procedura_id, datums) VALUES (?, ?, ?)",
                       (klienta_id, procedura_id, date_var.get()))
        conn.commit()
        messagebox.showinfo("Saglabāts", "✨ Vizīte veiksmīgi pierakstīta")

        name_var.set("")
        surname_var.set("")
        phone_var.set("")
        procedure_var.set("")
        date_var.set("")

    except sqlite3.IntegrityError as e:
        messagebox.showerror("Kļūda DB", f"DB kļūda: {e}")

def show_clients():
    win = tk.Toplevel(window)
    win.title("Visi klienti")
    win.geometry("400x400")
    win.configure(bg="#F7EFEA")
    ttk.Label(win, text="📋 Visi klienti", style="Title.TLabel").pack(pady=10)

    columns = ("vards", "uzvards", "talrunis")
    tree = ttk.Treeview(win, columns=columns, show="headings", height=15)
    tree.pack(padx=20, pady=10, fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col.capitalize())
        tree.column(col, width=100, anchor="center")

    cursor.execute("SELECT vards, uzvards, talrunis FROM klienti ORDER BY vards")
    for r in cursor.fetchall():
        tree.insert("", "end", values=r)

    ttk.Button(win, text="Aizvērt", command=win.destroy).pack(pady=10)

def show_visits():
    win = tk.Toplevel(window)
    win.title("Visas vizītes")
    win.geometry("500x400")
    win.configure(bg="#F7EFEA")
    ttk.Label(win, text="📋 Visas vizītes", style="Title.TLabel").pack(pady=10)

    columns = ("vards", "uzvards", "procedura", "datums")
    tree = ttk.Treeview(win, columns=columns, show="headings", height=15)
    tree.pack(padx=20, pady=10, fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col.capitalize())
        tree.column(col, width=100, anchor="center")

    cursor.execute("""
        SELECT k.vards, k.uzvards, p.veids, v.datums
        FROM vizites v
        JOIN klienti k ON v.klienta_id = k.id
        JOIN proceduras p ON v.procedura_id = p.id
        ORDER BY v.datums
    """)
    for r in cursor.fetchall():
        tree.insert("", "end", values=r)

    ttk.Button(win, text="Aizvērt", command=win.destroy).pack(pady=10)

btn_frame = tk.Frame(window, bg="#F7EFEA")
btn_frame.pack(pady=20)
ttk.Button(btn_frame, text="💾 SAGLABĀT VIZĪTI", command=save_visit).pack(side="left", padx=10)
ttk.Button(btn_frame, text="📋 SKATĪT VIZĪTES", command=show_visits).pack(side="left", padx=10)
ttk.Button(btn_frame, text="👥 SKATĪT KLIENTUS", command=show_clients).pack(side="left", padx=10)

window.mainloop()
conn.close()
