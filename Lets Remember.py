import tkinter as tk
from tkinter import messagebox, ttk, colorchooser, filedialog
from datetime import datetime
import json
import os
import sys

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import jdatetime
    HAS_JALALI = True
except ImportError:
    HAS_JALALI = False

try:
    from waxt import DateTime as WaxtDateTime
    HAS_HIJRI = True
except ImportError:
    HAS_HIJRI = False

DEFAULT_THEME = {
    "bg": "#1e1e2e",
    "card": "#2a2a3d",
    "accent": "#7c3aed",
    "text": "#e0e0e0",
    "muted": "#9ca3af",
    "success": "#34d399",
}

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, "config.json")


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_config(data):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        messagebox.showerror("Config Error", f"Could not save config:\n{e}")


def ask_save_folder():
    temp = tk.Tk()
    temp.withdraw()
    messagebox.showinfo(
        "First Run",
        "Welcome! Please choose a folder where the app will save its settings."
    )
    folder = filedialog.askdirectory(title="Choose settings folder")
    temp.destroy()
    return folder


config = load_config()
SAVE_DIR = config.get("save_dir")

if not SAVE_DIR:
    SAVE_DIR = ask_save_folder()
    if not SAVE_DIR:
        SAVE_DIR = os.path.join(os.path.expanduser("~"), ".how_long_ago")
    os.makedirs(SAVE_DIR, exist_ok=True)
    save_config({"save_dir": SAVE_DIR})

SETTINGS_FILE = os.path.join(SAVE_DIR, "settings.json")

theme = dict(DEFAULT_THEME)
bg_image_path = None
bg_photo = None

if os.path.exists(SETTINGS_FILE):
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        for k in DEFAULT_THEME:
            if k in saved:
                theme[k] = saved[k]
        bg_image_path = saved.get("bg_image")
    except Exception:
        pass

root = tk.Tk()
root.title("How long ago?")
root.geometry("620x730")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")

bg_label = tk.Label(root, bd=0, highlightthickness=0)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)
bg_label.lower()

header = tk.Frame(root)
header.pack(fill="x", pady=(18, 4))

title_label = tk.Label(header, text="⏳ How long ago?", font=("Segoe UI", 20, "bold"))
title_label.pack()

subtitle = tk.Label(header, text="Calculate the exact time between a past date and now",
                    font=("Segoe UI", 9))
subtitle.pack(pady=(2, 0))

top_bar = tk.Frame(root)
top_bar.pack(fill="x", padx=22, pady=(0, 5))

settings_btn = tk.Button(top_bar, text="⚙ Settings", font=("Segoe UI", 9),
                         relief="flat", bd=0, cursor="hand2")
settings_btn.pack(side="right")

card = tk.Frame(root, bd=0, highlightthickness=0)
card.pack(fill="x", padx=22, pady=(5, 8))

cal_title = tk.Label(card, text="📅  Calendar type", font=("Segoe UI", 11, "bold"))
cal_title.pack(anchor="w", padx=14, pady=(10, 4))

calendar_var = tk.StringVar(value="gregorian")

cal_inner = tk.Frame(card)
cal_inner.pack(fill="x", padx=14, pady=(0, 10))

cal_options = [
    ("Gregorian (Miladi)", "gregorian"),
    ("Jalali (Shamsi)", "jalali"),
    ("Hijri (Qamari)", "hijri"),
]

for i, (text, value) in enumerate(cal_options):
    rb = ttk.Radiobutton(cal_inner, text=text, variable=calendar_var,
                         value=value, style="TRadiobutton")
    rb.grid(row=0, column=i, padx=(0, 14), sticky="w")

fields_card = tk.Frame(root, bd=0, highlightthickness=0)
fields_card.pack(fill="x", padx=22, pady=(0, 8))

fields_title = tk.Label(fields_card, text="🗓  Date & time", font=("Segoe UI", 11, "bold"))
fields_title.pack(anchor="w", padx=14, pady=(10, 4))

fields_inner = tk.Frame(fields_card)
fields_inner.pack(fill="x", padx=14, pady=(0, 10))

fields = [
    ("Year *", "year_entry", "e.g., 2020 or 1399"),
    ("Month", "month_entry", "1–12, default 1"),
    ("Day", "day_entry", "1–31, default 1"),
    ("Hour", "hour_entry", "0–23, default 0"),
    ("Minute", "minute_entry", "0–59, default 0"),
    ("Second", "second_entry", "0–59, default 0"),
]

entries = {}
entry_widgets = []
for idx, (label_text, var_name, hint_text) in enumerate(fields):
    row = tk.Frame(fields_inner)
    row.pack(fill="x", pady=2)

    lbl = tk.Label(row, text=label_text, width=8, anchor="w", font=("Segoe UI", 10))
    lbl.pack(side="left")

    ent = tk.Entry(row, width=14, font=("Segoe UI", 10),
                   relief="flat", bd=0, highlightthickness=1, insertbackground="white")
    ent.pack(side="left", padx=(4, 8), ipady=3)

    hint_lbl = tk.Label(row, text=hint_text, font=("Segoe UI", 8), anchor="w")
    hint_lbl.pack(side="left", fill="x", expand=True)

    entries[var_name] = ent
    entry_widgets.append((lbl, ent, hint_lbl, row))

year_entry = entries["year_entry"]
month_entry = entries["month_entry"]
day_entry = entries["day_entry"]
hour_entry = entries["hour_entry"]
minute_entry = entries["minute_entry"]
second_entry = entries["second_entry"]

hint = tk.Label(root, text="* Year is required. If you choose Jalali or Hijri, enter the date in that calendar.",
                font=("Segoe UI", 8), justify="left")
hint.pack(pady=(4, 6))


def build_converter(calendar_type):
    year_str = year_entry.get().strip()
    if not year_str:
        messagebox.showwarning("Missing Year", "Year is required.")
        return None

    def get_int(entry, default):
        val = entry.get().strip()
        if not val:
            return default
        try:
            return int(val)
        except ValueError:
            raise ValueError(f"Invalid number: {val}")

    try:
        year = int(year_str)
        month = get_int(month_entry, 1)
        day = get_int(day_entry, 1)
        hour = get_int(hour_entry, 0)
        minute = get_int(minute_entry, 0)
        second = get_int(second_entry, 0)
    except ValueError as e:
        messagebox.showerror("Invalid Input", str(e))
        return None

    try:
        if calendar_type == "gregorian":
            return datetime(year, month, day, hour, minute, second)

        elif calendar_type == "jalali":
            if not HAS_JALALI:
                messagebox.showerror("Missing Library", "Please install jdatetime:\npip install jdatetime")
                return None
            jd = jdatetime.datetime(year, month, day, hour, minute, second)
            gd = jd.togregorian()
            return datetime(gd.year, gd.month, gd.day, gd.hour, gd.minute, gd.second)

        elif calendar_type == "hijri":
            if not HAS_HIJRI:
                messagebox.showerror("Missing Library", "Please install waxt:\npip install waxt")
                return None
            wd = WaxtDateTime(year, month, day, hour, minute, second, calendar="hijri")
            gd = wd.to_calendar("gregorian").to_datetime()
            return gd

    except Exception as e:
        messagebox.showerror("Invalid Date", f"Could not convert date:\n{e}")
        return None


def calculate_distance():
    cal_type = calendar_var.get()
    past = build_converter(cal_type)
    if past is None:
        return

    now = datetime.now()
    if past > now:
        result_text.set("⚠  The date you entered is in the future. Please enter a past date.")
        return

    years = now.year - past.year
    months = now.month - past.month
    days = now.day - past.day
    hours = now.hour - past.hour
    minutes = now.minute - past.minute
    seconds = now.second - past.second

    if seconds < 0:
        seconds += 60
        minutes -= 1
    if minutes < 0:
        minutes += 60
        hours -= 1
    if hours < 0:
        hours += 24
        days -= 1
    if days < 0:
        prev_month = now.month - 1 if now.month > 1 else 12
        prev_year = now.year if now.month > 1 else now.year - 1

        if prev_month in (1, 3, 5, 7, 8, 10, 12):
            days_in_prev_month = 31
        elif prev_month in (4, 6, 9, 11):
            days_in_prev_month = 30
        else:
            if (prev_year % 4 == 0 and prev_year % 100 != 0) or (prev_year % 400 == 0):
                days_in_prev_month = 29
            else:
                days_in_prev_month = 28

        days += days_in_prev_month
        months -= 1
    if months < 0:
        months += 12
        years -= 1

    cal_label = {"gregorian": "Gregorian", "jalali": "Jalali (Shamsi)", "hijri": "Hijri (Qamari)"}[cal_type]
    result_text.set(
        f"Calendar: {cal_label}\n"
        f"Gregorian equivalent: {past.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"⏱  Difference:\n"
        f"   {years} years, {months} months, {days} days\n"
        f"   {hours} hours, {minutes} minutes, {seconds} seconds"
    )


calc_button = ttk.Button(root, text="Calculate Distance ⚡", style="Accent.TButton",
                         command=calculate_distance)
calc_button.pack(pady=6, ipadx=18, ipady=5)

result_card = tk.Frame(root, bd=0, highlightthickness=0)
result_card.pack(fill="x", padx=22, pady=(8, 18))

result_title = tk.Label(result_card, text="📊  Result", font=("Segoe UI", 11, "bold"))
result_title.pack(anchor="w", padx=14, pady=(8, 4))

result_text = tk.StringVar()
result_text.set("No calculation yet. Fill the fields and click Calculate.")

result_label = tk.Label(result_card, textvariable=result_text, font=("Segoe UI", 10),
                        justify="left", anchor="nw", wraplength=540)
result_label.pack(fill="x", padx=14, pady=(0, 12))


def apply_theme():
    root.configure(bg=theme["bg"])
    bg_label.configure(bg=theme["bg"])
    header.configure(bg=theme["bg"])
    top_bar.configure(bg=theme["bg"])
    title_label.configure(bg=theme["bg"], fg=theme["text"])
    subtitle.configure(bg=theme["bg"], fg=theme["muted"])
    settings_btn.configure(bg=theme["bg"], fg=theme["muted"],
                           activebackground=theme["bg"], activeforeground=theme["accent"])
    hint.configure(bg=theme["bg"], fg=theme["muted"])

    for c in (card, cal_inner, fields_card, fields_inner, result_card):
        c.configure(bg=theme["card"])
    for lbl in (cal_title, fields_title, result_title):
        lbl.configure(bg=theme["card"], fg=theme["text"])

    for lbl, ent, hint_lbl, row in entry_widgets:
        row.configure(bg=theme["card"])
        lbl.configure(bg=theme["card"], fg=theme["text"])
        hint_lbl.configure(bg=theme["card"], fg=theme["muted"])
        ent.configure(bg="#3a3a50", fg=theme["text"], insertbackground=theme["text"],
                      highlightbackground="#4a4a60", highlightcolor=theme["accent"])

    result_label.configure(bg=theme["card"], fg=theme["success"])

    style.configure("TRadiobutton", background=theme["card"], foreground=theme["text"],
                    font=("Segoe UI", 10))
    style.map("TRadiobutton", background=[("active", theme["card"])],
              foreground=[("active", theme["accent"])])
    style.configure("Accent.TButton", background=theme["accent"], foreground="white",
                    font=("Segoe UI", 11, "bold"), borderwidth=0, focusthickness=0)
    style.map("Accent.TButton",
              background=[("active", theme["accent"]), ("pressed", theme["accent"])])


def apply_background_image():
    global bg_photo
    if bg_image_path and HAS_PIL and os.path.exists(bg_image_path):
        try:
            img = Image.open(bg_image_path)
            img = img.resize((620, 730), Image.LANCZOS)
            bg_photo = ImageTk.PhotoImage(img)
            bg_label.configure(image=bg_photo)
            bg_label.image = bg_photo
            bg_label.lower()
        except Exception as e:
            messagebox.showerror("Image Error", f"Could not load image:\n{e}")
    else:
        bg_photo = None
        bg_label.configure(image="")


def save_settings(silent=False):
    data = dict(theme)
    data["bg_image"] = bg_image_path
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        if not silent:
            messagebox.showinfo("Saved", f"Settings saved to:\n{SETTINGS_FILE}")
    except Exception as e:
        messagebox.showerror("Save Error", f"Could not save settings:\n{e}")


def reset_settings():
    global bg_image_path, bg_photo
    for k, v in DEFAULT_THEME.items():
        theme[k] = v
    bg_image_path = None
    bg_photo = None
    bg_label.configure(image="")
    apply_theme()
    apply_background_image()
    if os.path.exists(SETTINGS_FILE):
        try:
            os.remove(SETTINGS_FILE)
        except Exception:
            pass
    messagebox.showinfo("Reset", "Settings reset to default.")


def open_settings():
    win = tk.Toplevel(root)
    win.title("Settings")
    win.geometry("380x500")
    win.configure(bg=theme["bg"])
    win.resizable(False, False)

    tk.Label(win, text="🎨 Appearance", font=("Segoe UI", 13, "bold"),
             bg=theme["bg"], fg=theme["text"]).pack(pady=(15, 10))

    color_keys = [
        ("Background color", "bg"),
        ("Card color", "card"),
        ("Accent color", "accent"),
        ("Text color", "text"),
        ("Muted text color", "muted"),
        ("Success/result color", "success"),
    ]

    def pick_color(key):
        color = colorchooser.askcolor(color=theme[key], title=f"Choose {key} color")[1]
        if color:
            theme[key] = color
            apply_theme()
            win.configure(bg=theme["bg"])
            for w in win.winfo_children():
                if isinstance(w, tk.Label):
                    w.configure(bg=theme["bg"], fg=theme["text"])

    for label_text, key in color_keys:
        row = tk.Frame(win, bg=theme["bg"])
        row.pack(fill="x", padx=20, pady=4)
        tk.Label(row, text=label_text, bg=theme["bg"], fg=theme["text"],
                 font=("Segoe UI", 10), anchor="w").pack(side="left", fill="x", expand=True)
        tk.Button(row, text="Pick", command=lambda k=key: pick_color(k),
                  bg=theme["accent"], fg="white", relief="flat", bd=0,
                  font=("Segoe UI", 9), cursor="hand2").pack(side="right")

    tk.Label(win, text="🖼 Background image", font=("Segoe UI", 12, "bold"),
             bg=theme["bg"], fg=theme["text"]).pack(pady=(20, 5))

    def choose_image():
        global bg_image_path
        path = filedialog.askopenfilename(
            title="Choose background image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if path:
            bg_image_path = path
            apply_background_image()

    def clear_image():
        global bg_image_path, bg_photo
        bg_image_path = None
        bg_photo = None
        bg_label.configure(image="")
        apply_theme()

    img_row = tk.Frame(win, bg=theme["bg"])
    img_row.pack(pady=5)
    tk.Button(img_row, text="Choose image", command=choose_image,
              bg=theme["accent"], fg="white", relief="flat", bd=0,
              font=("Segoe UI", 9), cursor="hand2").pack(side="left", padx=5)
    tk.Button(img_row, text="Clear image", command=clear_image,
              bg=theme["card"], fg=theme["text"], relief="flat", bd=0,
              font=("Segoe UI", 9), cursor="hand2").pack(side="left", padx=5)

    btn_row = tk.Frame(win, bg=theme["bg"])
    btn_row.pack(pady=20)
    tk.Button(btn_row, text="💾 Save", command=save_settings,
              bg=theme["accent"], fg="white", relief="flat", bd=0,
              font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
    tk.Button(btn_row, text="🔄 Reset", command=reset_settings,
              bg=theme["card"], fg=theme["text"], relief="flat", bd=0,
              font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
    tk.Button(btn_row, text="Close", command=win.destroy,
              bg=theme["card"], fg=theme["text"], relief="flat", bd=0,
              font=("Segoe UI", 10), cursor="hand2").pack(side="left", padx=6)


def on_close():
    save_settings(silent=True)
    root.destroy()


settings_btn.configure(command=open_settings)
root.protocol("WM_DELETE_WINDOW", on_close)

apply_theme()
apply_background_image()
root.mainloop()