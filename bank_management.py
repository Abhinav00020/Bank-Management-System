import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import mysql.connector
import hashlib
import os


BANK_NAME = "HDFC Bank"
BG_BLUE   = "#004C8F"
BG_DARK   = "#1A2B4A"
BG_LIGHT  = "#F5F7FA"
RED       = "#E31E24"
WHITE     = "#FFFFFF"
GOLD      = "#C9920A"
TEXT_GRAY = "#6b7280"
SUCCESS   = "#10b981"


IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")


_images = {}

def load_img(filename, size=(44, 44)):
    path = os.path.join(IMG_DIR, filename)
    if not os.path.exists(path):
        return None
    try:
        img = Image.open(path).convert("RGBA").resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except:
        return None

# -------------------- DATABASE --------------------
def db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",           
        database="hdfc_bank"
    )

def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()

def setup_database():
    try:
        con = mysql.connector.connect(host="localhost", user="root", password="password")
        cur = con.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS hdfc_bank")
        cur.execute("USE hdfc_bank")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                acc_no     VARCHAR(20) PRIMARY KEY,
                name       VARCHAR(100) NOT NULL,
                pin_hash   VARCHAR(64)  NOT NULL,
                balance    BIGINT       DEFAULT 0,
                created_at DATE         DEFAULT (CURDATE())
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id         INT AUTO_INCREMENT PRIMARY KEY,
                acc_no     VARCHAR(20)  NOT NULL,
                type       VARCHAR(30)  NOT NULL,
                amount     BIGINT       NOT NULL,
                note       VARCHAR(200),
                created_at DATETIME     DEFAULT NOW()
            )
        """)
        con.commit()
        con.close()
    except Exception as e:
        messagebox.showerror("DB Setup Error", str(e))


def clear():
    for w in root.winfo_children():
        w.destroy()

def make_entry(parent, show=None, width=None):
    kw = dict(font=("Segoe UI", 11), relief="flat", bd=0,
              highlightthickness=2, highlightbackground="#D1D5DB",
              highlightcolor=BG_BLUE, bg=WHITE, fg=BG_DARK)
    if width:
        kw["width"] = width
    e = tk.Entry(parent, **kw)
    if show:
        e.config(show=show)
    return e

def make_btn(parent, text, command, bg=BG_BLUE, fg=WHITE, width=24, pady_val=11):
    return tk.Button(parent, text=text, command=command,
                     font=("Segoe UI", 11, "bold"),
                     bg=bg, fg=fg, relief="flat",
                     activebackground="#002f6c", activeforeground=WHITE,
                     cursor="hand2", width=width, pady=pady_val)

def field(parent, label_text, show=None):
    """Label + Entry. Entry pura fill hoga."""
    tk.Label(parent, text=label_text,
             font=("Segoe UI", 10, "bold"),
             fg=TEXT_GRAY, bg=WHITE).pack(anchor="w", pady=(14, 3))
    e = make_entry(parent, show=show)
    e.pack(fill="x", ipady=8)
    return e


def make_popup(title, color, emoji, width=460, height=540):
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry(f"{width}x{height}")
    win.configure(bg=WHITE)
    win.resizable(False, True)   
    win.grab_set()

    # Coloured header
    hdr = tk.Frame(win, bg=color, height=64)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)
    tk.Label(hdr, text=f"{emoji}  {title}",
             font=("Segoe UI", 14, "bold"), fg=WHITE, bg=color).pack(expand=True)

    
    canvas = tk.Canvas(win, bg=WHITE, highlightthickness=0)
    sb = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    body = tk.Frame(canvas, bg=WHITE, padx=36, pady=16)
    win_id = canvas.create_window((0, 0), window=body, anchor="nw")

    def _resize(e=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(win_id, width=canvas.winfo_width())

    body.bind("<Configure>", _resize)
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width))
    # Mouse wheel scroll
    win.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    return win, body

def draw_navbar(subtitle="Admin Panel"):
    nav = tk.Frame(root, bg=BG_BLUE, height=68)
    nav.pack(fill="x")
    nav.pack_propagate(False)

    logo_img = load_img("logo.png", size=(130, 40))
    if logo_img:
        _images["logo"] = logo_img
        tk.Label(nav, image=logo_img, bg=BG_BLUE).pack(side="left", padx=20)
    else:
        tk.Label(nav, text="🏦 " + BANK_NAME, font=("Segoe UI", 16, "bold"),
                 fg=WHITE, bg=BG_BLUE).pack(side="left", padx=20)

    tk.Label(nav, text=subtitle, font=("Segoe UI", 10),
             fg="white", bg=BG_BLUE).pack(side="right", padx=24)

def draw_sub_nav(items):
    bar = tk.Frame(root, bg=BG_DARK, height=44)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    for text, cmd in items:
        tk.Button(bar, text=text, command=cmd,
                  font=("Segoe UI", 10, "bold"),
                  fg=WHITE, bg=BG_DARK, relief="flat",
                  activebackground=BG_BLUE, activeforeground=WHITE,
                  cursor="hand2", padx=20, pady=10).pack(side="left")

def bank_panel():
    clear()
    root.configure(bg=BG_LIGHT)
    draw_navbar("Admin Panel")
    draw_sub_nav([("🏠 Dashboard", bank_panel), ("🏧 ATM Machine", atm_login)])

    # Welcome banner
    top = tk.Frame(root, bg=BG_BLUE)
    top.pack(fill="x")
    tk.Label(top, text="Welcome, Bank Manager",
             font=("Segoe UI", 20, "bold"), fg=WHITE, bg=BG_BLUE).pack(pady=(18, 4))
    tk.Label(top, text="Manage accounts, deposits, withdrawals and transfers",
             font=("Segoe UI", 10), fg="white", bg=BG_BLUE).pack(pady=(0, 18))

    # Stats
    stats_row = tk.Frame(root, bg=BG_LIGHT)
    stats_row.pack(fill="x", padx=24, pady=20)
    try:
        con = db(); cur = con.cursor()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(balance),0) FROM accounts")
        acc_count, total_bal = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM transactions")
        txn_count = cur.fetchone()[0]
        con.close()
    except:
        acc_count, total_bal, txn_count = 0, 0, 0

    for stat, label, col in [
        (f"\u20b9{int(total_bal):,}", "Total Bank Balance", BG_BLUE),
        (str(acc_count),              "Total Accounts",     BG_DARK),
        (str(txn_count),              "Total Transactions", "#0F6E56"),
    ]:
        c = tk.Frame(stats_row, bg=col, padx=20, pady=20)
        c.pack(side="left", expand=True, fill="both", padx=8)
        tk.Label(c, text=stat,  font=("Segoe UI", 24, "bold"), fg=WHITE, bg=col).pack()
        tk.Label(c, text=label, font=("Segoe UI", 10),          fg="white", bg=col).pack()

    # Quick Actions
    mid = tk.Frame(root, bg=BG_LIGHT)
    mid.pack(fill="both", expand=True, padx=24, pady=(0, 20))
    tk.Label(mid, text="Quick Actions",
             font=("Segoe UI", 13, "bold"), fg=BG_DARK, bg=BG_LIGHT).pack(anchor="w", pady=(0, 12))

    grid = tk.Frame(mid, bg=BG_LIGHT)
    grid.pack()

    actions = [
        ("Open Account",        open_account, BG_BLUE,    "users.png",        "\U0001f4c2"),
        ("Deposit",             deposit,      "#0F6E56",  "admin.png",        "\U0001f4b0"),
        ("Withdraw",            withdraw,     "#993C1D",  "withdraw.png",     "\U0001f4b8"),
        ("Transfer Funds",      transfer,     "#534AB7",  "transactions.png", "\U0001f504"),
        ("Check Balance",       balance,      BG_DARK,    "users.png",        "\U0001f4ca"),
        ("Transaction History", history,      "#854F0B",  "transactions.png", "\U0001f4cb"),
    ]

    for idx, (label, cmd, col, img_file, emoji) in enumerate(actions):
        r, c = divmod(idx, 3)
        card = tk.Frame(grid, bg=col, width=200, height=150, cursor="hand2")
        card.grid(row=r, column=c, padx=10, pady=10)
        card.pack_propagate(False)

        img = load_img(img_file, size=(44, 44))
        if img:
            key = f"act_{idx}"
            _images[key] = img
            tk.Label(card, image=img, bg=col).pack(pady=(16, 0))
        else:
            tk.Label(card, text=emoji, font=("Segoe UI", 26),
                     fg=WHITE, bg=col).pack(pady=(14, 0))

        tk.Label(card, text=label, font=("Segoe UI", 11, "bold"),
                 fg=WHITE, bg=col, wraplength=170).pack(pady=(6, 0))
        tk.Button(card, text="Open \u2192", command=cmd,
                  font=("Segoe UI", 9, "bold"),
                  bg=WHITE, fg=col, relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(pady=8)

def open_account():
    win, body = make_popup("Open New Account", BG_BLUE, "\U0001f4c2")

    img = load_img("users.png", size=(64, 64))
    if img:
        _images["oa"] = img
        tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))

    acc_e  = field(body, "Account No")
    name_e = field(body, "Full Name")
    pin_e  = field(body, "PIN (secret)", show="*")

    def create():
        acc  = acc_e.get().strip()
        name = name_e.get().strip()
        pin  = pin_e.get().strip()
        if not acc or not name or not pin:
            messagebox.showerror("Error", "Saare fields baro!", parent=win); return
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT acc_no FROM accounts WHERE acc_no=%s", (acc,))
            if cur.fetchone():
                messagebox.showerror("Error", "Account already exists!", parent=win)
                con.close(); return
            cur.execute(
                "INSERT INTO accounts (acc_no,name,pin_hash,balance) VALUES (%s,%s,%s,%s)",
                (acc, name, hash_pin(pin), 0))
            con.commit(); con.close()
            messagebox.showinfo("Success",
                f"\u2705 Account ban gaya!\nAcc: {acc}\nNaam: {name}", parent=win)
            win.destroy(); bank_panel()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    make_btn(body, "\u2705  Create Account", create).pack(fill="x", pady=20)

def deposit():
    win, body = make_popup("Deposit Money", "#0F6E56", "\U0001f4b0", height=460)

    img = load_img("admin.png", size=(64, 64))
    if img:
        _images["dep"] = img
        tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))

    acc_e = field(body, "Account No")
    amt_e = field(body, "Amount (\u20b9)")

    def save():
        acc = acc_e.get().strip()
        try:
            amount = int(amt_e.get()); assert amount > 0
        except:
            messagebox.showerror("Error", "Valid amount daalo!", parent=win); return
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT name FROM accounts WHERE acc_no=%s", (acc,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "Account nahi mila!", parent=win)
                con.close(); return
            cur.execute("UPDATE accounts SET balance=balance+%s WHERE acc_no=%s", (amount, acc))
            cur.execute("INSERT INTO transactions (acc_no,type,amount,note) VALUES (%s,%s,%s,%s)",
                        (acc, "Deposit", amount, "Bank Deposit"))
            con.commit(); con.close()
            messagebox.showinfo("Success",
                f"\u2705 \u20b9{amount:,} deposit hua\n{row[0]} ke account mein!", parent=win)
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    make_btn(body, "\U0001f4b0  Deposit Now", save, bg="#0F6E56").pack(fill="x", pady=20)

def withdraw():
    win, body = make_popup("Withdraw Money", RED, "\U0001f4b8", height=460)

    img = load_img("withdraw.png", size=(64, 64))
    if img:
        _images["wd"] = img
        tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))

    acc_e = field(body, "Account No")
    amt_e = field(body, "Amount (\u20b9)")

    def save():
        acc = acc_e.get().strip()
        try:
            amount = int(amt_e.get()); assert amount > 0
        except:
            messagebox.showerror("Error", "Valid amount daalo!", parent=win); return
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT name, balance FROM accounts WHERE acc_no=%s", (acc,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "Account nahi mila!", parent=win)
                con.close(); return
            name, bal = row
            if bal < amount:
                messagebox.showerror("Error",
                    f"Insufficient Balance!\nAvailable: \u20b9{bal:,}", parent=win)
                con.close(); return
            cur.execute("UPDATE accounts SET balance=balance-%s WHERE acc_no=%s", (amount, acc))
            cur.execute("INSERT INTO transactions (acc_no,type,amount,note) VALUES (%s,%s,%s,%s)",
                        (acc, "Withdraw", amount, "Bank Withdrawal"))
            con.commit(); con.close()
            messagebox.showinfo("Success",
                f"\u2705 \u20b9{amount:,} withdraw hua\n{name} ke account se!", parent=win)
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    make_btn(body, "\U0001f4b8  Withdraw Now", save, bg=RED).pack(fill="x", pady=20)

def transfer():
    win, body = make_popup("Fund Transfer", "#534AB7", "\U0001f504", height=520)

    img = load_img("transactions.png", size=(64, 64))
    if img:
        _images["tr"] = img
        tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))

    from_e = field(body, "From Account No")
    to_e   = field(body, "To Account No")
    amt_e  = field(body, "Amount (\u20b9)")

    def send():
        s = from_e.get().strip()
        r = to_e.get().strip()
        try:
            amount = int(amt_e.get()); assert amount > 0
        except:
            messagebox.showerror("Error", "Valid amount daalo!", parent=win); return
        if s == r:
            messagebox.showerror("Error",
                "Sender aur receiver alag hone chahiye!", parent=win); return
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT name, balance FROM accounts WHERE acc_no=%s", (s,))
            s_row = cur.fetchone()
            if not s_row:
                messagebox.showerror("Error", "Sender account nahi mila!", parent=win)
                con.close(); return
            if s_row[1] < amount:
                messagebox.showerror("Error",
                    f"Insufficient Balance!\nAvailable: \u20b9{s_row[1]:,}", parent=win)
                con.close(); return
            cur.execute("SELECT name FROM accounts WHERE acc_no=%s", (r,))
            r_row = cur.fetchone()
            if not r_row:
                messagebox.showerror("Error", "Receiver account nahi mila!", parent=win)
                con.close(); return
            cur.execute("UPDATE accounts SET balance=balance-%s WHERE acc_no=%s", (amount, s))
            cur.execute("UPDATE accounts SET balance=balance+%s WHERE acc_no=%s", (amount, r))
            cur.execute("INSERT INTO transactions (acc_no,type,amount,note) VALUES (%s,%s,%s,%s)",
                        (s, "Transfer Out", amount, f"To {r}"))
            cur.execute("INSERT INTO transactions (acc_no,type,amount,note) VALUES (%s,%s,%s,%s)",
                        (r, "Transfer In",  amount, f"From {s}"))
            con.commit(); con.close()
            messagebox.showinfo("Success",
                f"\u2705 \u20b9{amount:,} transfer hua!\nFrom: {s_row[0]}\nTo:   {r_row[0]}",
                parent=win)
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    make_btn(body, "\U0001f504  Transfer Now", send, bg="#534AB7").pack(fill="x", pady=20)

def balance():
    win, body = make_popup("Check Balance", BG_DARK, "\U0001f4ca", height=400)

    img = load_img("users.png", size=(64, 64))
    if img:
        _images["bal"] = img
        tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))

    acc_e = field(body, "Account No")

    result_var = tk.StringVar()
    result_lbl = tk.Label(body, textvariable=result_var,
                          font=("Segoe UI", 14, "bold"),
                          fg=BG_BLUE, bg=WHITE, justify="center")
    result_lbl.pack(pady=16)

    def check():
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT name, balance FROM accounts WHERE acc_no=%s",
                        (acc_e.get().strip(),))
            row = cur.fetchone(); con.close()
            if row:
                result_var.set(f"\U0001f464  {row[0]}\n\U0001f4b0  Balance: \u20b9{row[1]:,}")
                result_lbl.config(fg=SUCCESS)
            else:
                result_var.set("\u274c  Account nahi mila!")
                result_lbl.config(fg=RED)
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    make_btn(body, "\U0001f50d  Check Now", check).pack(fill="x", pady=8)

def history():
    win = tk.Toplevel(root)
    win.title("Transaction History")
    win.geometry("820x580")
    win.configure(bg=BG_LIGHT)
    win.grab_set()

    hdr = tk.Frame(win, bg=GOLD, height=62)
    hdr.pack(fill="x"); hdr.pack_propagate(False)
    img = load_img("transactions.png", size=(36, 36))
    if img:
        _images["hist"] = img
        tk.Label(hdr, image=img, bg=GOLD).pack(side="left", padx=16, pady=13)
    tk.Label(hdr, text="Transaction History",
             font=("Segoe UI", 14, "bold"), fg=WHITE, bg=GOLD).pack(side="left")

    # Filter bar
    fbar = tk.Frame(win, bg=WHITE, pady=10, padx=16,
                    highlightthickness=1, highlightbackground="#E5E7EB")
    fbar.pack(fill="x")
    tk.Label(fbar, text="Filter Acc No:", font=("Segoe UI", 10, "bold"),
             fg=BG_DARK, bg=WHITE).pack(side="left")
    filter_e = make_entry(fbar, width=16)
    filter_e.pack(side="left", padx=8, ipady=5)
    tk.Button(fbar, text="\U0001f50d Filter", font=("Segoe UI", 10), bg=BG_BLUE, fg=WHITE,
              relief="flat", cursor="hand2", padx=12, pady=5,
              command=lambda: load_data(filter_e.get().strip())).pack(side="left")
    tk.Button(fbar, text="\U0001f504 Show All", font=("Segoe UI", 10), bg=BG_DARK, fg=WHITE,
              relief="flat", cursor="hand2", padx=12, pady=5,
              command=lambda: load_data()).pack(side="left", padx=6)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", font=("Segoe UI", 10), rowheight=30,
                    background=WHITE, fieldbackground=WHITE, foreground=BG_DARK)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                    background=BG_BLUE, foreground=WHITE)
    style.map("Treeview", background=[("selected", BG_BLUE)])

    cols = ("ID", "Acc No", "Type", "Amount (\u20b9)", "Note", "Date & Time")
    tree = ttk.Treeview(win, columns=cols, show="headings", selectmode="browse")
    widths = [50, 100, 130, 110, 200, 190]
    for col, w in zip(cols, widths):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="center")
    tree.tag_configure("cr", foreground=SUCCESS)
    tree.tag_configure("dr", foreground=RED)

    vsb = ttk.Scrollbar(win, orient="vertical",   command=tree.yview)
    hsb = ttk.Scrollbar(win, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    hsb.pack(side="bottom", fill="x", padx=16)
    tree.pack(side="left", fill="both", expand=True, padx=(16,0), pady=8)
    vsb.pack(side="right", fill="y", pady=8, padx=(0,4))

    def load_data(acc_filter=""):
        for item in tree.get_children():
            tree.delete(item)
        try:
            con = db(); cur = con.cursor()
            if acc_filter:
                cur.execute(
                    "SELECT id,acc_no,type,amount,note,created_at FROM transactions "
                    "WHERE acc_no=%s ORDER BY id DESC", (acc_filter,))
            else:
                cur.execute(
                    "SELECT id,acc_no,type,amount,note,created_at FROM transactions "
                    "ORDER BY id DESC")
            for row in cur.fetchall():
                tag = "cr" if "In" in str(row[2]) or "Deposit" in str(row[2]) else "dr"
                tree.insert("", "end",
                            values=(row[0], row[1], row[2],
                                    f"\u20b9{row[3]:,}", row[4], row[5]),
                            tags=(tag,))
            con.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win)

    load_data()

def atm_login():
    clear()
    root.configure(bg=BG_DARK)
    draw_navbar("ATM Machine \U0001f3e7")

    card = tk.Frame(root, bg=WHITE, padx=44, pady=36,
                    highlightthickness=2, highlightbackground=BG_BLUE)
    card.place(relx=0.5, rely=0.5, anchor="center")

    img = load_img("withdraw.png", size=(72, 72))
    if img:
        _images["atm_l"] = img
        tk.Label(card, image=img, bg=WHITE).pack(pady=(0, 8))

    tk.Label(card, text="\U0001f3e7  ATM Login",
             font=("Segoe UI", 18, "bold"), fg=BG_DARK, bg=WHITE).pack()
    tk.Label(card, text="Account No aur PIN daalo",
             font=("Segoe UI", 10), fg=TEXT_GRAY, bg=WHITE).pack(pady=(4, 18))

    tk.Label(card, text="Account No", font=("Segoe UI", 10, "bold"),
             fg=BG_DARK, bg=WHITE).pack(anchor="w")
    acc_e = make_entry(card, width=30)
    acc_e.pack(fill="x", ipady=8, pady=(3, 14))

    tk.Label(card, text="PIN", font=("Segoe UI", 10, "bold"),
             fg=BG_DARK, bg=WHITE).pack(anchor="w")
    pin_e = make_entry(card, show="*", width=30)
    pin_e.pack(fill="x", ipady=8, pady=(3, 20))

    def login():
        acc = acc_e.get().strip()
        pin = pin_e.get().strip()
        try:
            con = db(); cur = con.cursor()
            cur.execute(
                "SELECT acc_no,name,balance FROM accounts WHERE acc_no=%s AND pin_hash=%s",
                (acc, hash_pin(pin)))
            row = cur.fetchone(); con.close()
            if row:
                atm_menu(row)
            else:
                messagebox.showerror("Login Failed", "Invalid Account No ya PIN!")
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

    make_btn(card, "\U0001f510  Login", login, width=28).pack(fill="x")
    tk.Button(card, text="\u2190 Bank Panel", command=bank_panel,
              font=("Segoe UI", 10), fg=BG_BLUE, bg=WHITE,
              relief="flat", cursor="hand2", pady=8).pack(pady=(10, 0))

def atm_menu(data):
    acc, name, bal = data
    clear()
    root.configure(bg=BG_DARK)

    hdr = tk.Frame(root, bg=BG_BLUE, height=90)
    hdr.pack(fill="x"); hdr.pack_propagate(False)
    usr_img = load_img("users.png", size=(54, 54))
    if usr_img:
        _images["atm_u"] = usr_img
        tk.Label(hdr, image=usr_img, bg=BG_BLUE).pack(side="left", padx=20, pady=18)
    tk.Label(hdr, text=f"Welcome, {name}",
             font=("Segoe UI", 18, "bold"), fg=WHITE, bg=BG_BLUE).pack(anchor="w", pady=(18,2), padx=4)
    tk.Label(hdr, text=f"Account: {acc}",
             font=("Segoe UI", 10), fg="white", bg=BG_BLUE).pack(anchor="w", padx=4)

    bal_card = tk.Frame(root, bg=GOLD, padx=30, pady=20)
    bal_card.pack(fill="x", padx=30, pady=24)
    tk.Label(bal_card, text="Available Balance",
             font=("Segoe UI", 11), fg=WHITE, bg=GOLD).pack()
    bal_lbl = tk.Label(bal_card, text=f"\u20b9{bal:,}",
                       font=("Segoe UI", 32, "bold"), fg=WHITE, bg=GOLD)
    bal_lbl.pack()

    def refresh_balance():
        try:
            con = db(); cur = con.cursor()
            cur.execute("SELECT balance FROM accounts WHERE acc_no=%s", (acc,))
            bal_lbl.config(text=f"\u20b9{cur.fetchone()[0]:,}"); con.close()
        except: pass

    def atm_withdraw():
        win, body = make_popup("ATM Withdrawal", RED, "\U0001f4b8", height=480)
        img = load_img("withdraw.png", size=(64, 64))
        if img:
            _images["atmw"] = img
            tk.Label(body, image=img, bg=WHITE).pack(pady=(4, 6))
        amt_e = field(body, "Amount (\u20b9)")

        qf = tk.Frame(body, bg=WHITE)
        qf.pack(fill="x", pady=(4, 0))
        tk.Label(qf, text="Quick Select:", font=("Segoe UI", 9),
                 fg=TEXT_GRAY, bg=WHITE).pack(anchor="w", pady=(0, 4))
        qrow = tk.Frame(qf, bg=WHITE)
        qrow.pack(fill="x")
        for q in [500, 1000, 2000, 5000]:
            tk.Button(qrow, text=f"\u20b9{q:,}",
                      command=lambda v=q: [amt_e.delete(0,"end"), amt_e.insert(0, str(v))],
                      font=("Segoe UI", 10), bg="#E5E7EB", fg=BG_DARK,
                      relief="flat", cursor="hand2", padx=10, pady=6).pack(side="left", padx=4)

        def do():
            try:
                amount = int(amt_e.get()); assert amount > 0
            except:
                messagebox.showerror("Error", "Valid amount daalo!", parent=win); return
            try:
                con = db(); cur = con.cursor()
                cur.execute("SELECT balance FROM accounts WHERE acc_no=%s", (acc,))
                cur_bal = cur.fetchone()[0]
                if cur_bal < amount:
                    messagebox.showerror("Error",
                        f"Insufficient Balance!\nAvailable: \u20b9{cur_bal:,}", parent=win)
                    con.close(); return
                cur.execute("UPDATE accounts SET balance=balance-%s WHERE acc_no=%s", (amount, acc))
                cur.execute("INSERT INTO transactions (acc_no,type,amount,note) VALUES (%s,%s,%s,%s)",
                            (acc, "ATM Withdraw", amount, "ATM Withdrawal"))
                con.commit(); con.close()
                messagebox.showinfo("Success",
                    f"\u2705 \u20b9{amount:,} dispensed!\nPlease collect your cash.", parent=win)
                win.destroy(); refresh_balance()
            except Exception as e:
                messagebox.showerror("DB Error", str(e), parent=win)

        make_btn(body, "\U0001f4b8  Withdraw Cash", do, bg=RED).pack(fill="x", pady=20)

    def mini_stmt():
        win2 = tk.Toplevel(root)
        win2.title("Mini Statement")
        win2.geometry("620x420")
        win2.configure(bg=BG_LIGHT)
        win2.grab_set()
        hdr2 = tk.Frame(win2, bg=BG_BLUE, height=56)
        hdr2.pack(fill="x"); hdr2.pack_propagate(False)
        tk.Label(hdr2, text=f"\U0001f4c4  Mini Statement — {acc}",
                 font=("Segoe UI", 13, "bold"), fg=WHITE, bg=BG_BLUE).pack(expand=True)
        cols2 = ("Type", "Amount (\u20b9)", "Note", "Date")
        tree2 = ttk.Treeview(win2, columns=cols2, show="headings", height=12)
        for col in cols2:
            tree2.heading(col, text=col)
            tree2.column(col, width=140, anchor="center")
        tree2.tag_configure("cr", foreground=SUCCESS)
        tree2.tag_configure("dr", foreground=RED)
        tree2.pack(fill="both", expand=True, padx=16, pady=12)
        try:
            con = db(); cur = con.cursor()
            cur.execute(
                "SELECT type,amount,note,created_at FROM transactions "
                "WHERE acc_no=%s ORDER BY id DESC LIMIT 10", (acc,))
            for row in cur.fetchall():
                tag = "cr" if "In" in str(row[0]) or "Deposit" in str(row[0]) else "dr"
                tree2.insert("", "end",
                             values=(row[0], f"\u20b9{row[1]:,}", row[2], row[3]),
                             tags=(tag,))
            con.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e), parent=win2)

    btn_frame = tk.Frame(root, bg=BG_DARK)
    btn_frame.pack(pady=10)
    for text, cmd, col in [
        ("\U0001f4b8  Withdraw Cash",  atm_withdraw, RED),
        ("\U0001f4c4  Mini Statement", mini_stmt,    BG_DARK),
        ("\U0001f6aa  Exit ATM",       bank_panel,   "#4B5563"),
    ]:
        tk.Button(btn_frame, text=text, command=cmd,
                  font=("Segoe UI", 12, "bold"),
                  bg=col, fg=WHITE, relief="flat",
                  cursor="hand2", width=26, pady=14).pack(pady=7)


#  MAIN

root = tk.Tk()
root.title(f"{BANK_NAME} — Management System made by Abhinav")
root.geometry("960x680")
root.configure(bg=BG_LIGHT)
root.resizable(True, True)

setup_database()
bank_panel()
root.mainloop()
