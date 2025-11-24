# ...existing code...
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "students.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            note TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_student(name: str, age: str, note: str):
    if not name.strip():
        raise ValueError("Name is required")
    try:
        age_val = int(age) if age.strip() else None
    except ValueError:
        raise ValueError("Age must be a number")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO students (name, age, note, created_at) VALUES (?, ?, ?, ?)",
        (name.strip(), age_val, note.strip(), datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()

def load_students():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, note, created_at FROM students ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows

# GUI part (example) — integrates save and refresh
def build_gui():
    root = tk.Tk()
    root.title("Students")

    frm = ttk.Frame(root, padding=10)
    frm.grid(row=0, column=0, sticky="nsew")

    ttk.Label(frm, text="Name:").grid(row=0, column=0, sticky="w")
    name_entry = ttk.Entry(frm, width=30)
    name_entry.grid(row=0, column=1, sticky="w")

    ttk.Label(frm, text="Age:").grid(row=1, column=0, sticky="w")
    age_entry = ttk.Entry(frm, width=10)
    age_entry.grid(row=1, column=1, sticky="w")

    ttk.Label(frm, text="Note:").grid(row=2, column=0, sticky="nw")
    note_text = tk.Text(frm, width=30, height=4)
    note_text.grid(row=2, column=1, sticky="w")

    students_label = ttk.Label(frm, text="", anchor="nw", justify="left")
    students_label.grid(row=4, column=0, columnspan=2, pady=(10,0), sticky="nsew")

    def refresh_students_label():
        rows = load_students()
        if not rows:
            students_label.config(text="Nuk ka regjistrime.")
            return
        lines = []
        for r in rows:
            id_, name, age, note, created = r
            age_str = str(age) if age is not None else "-"
            short_note = (note[:60] + "...") if note and len(note) > 60 else (note or "")
            lines.append(f"{id_}: {name} | age: {age_str} | {short_note}")
        students_label.config(text="\n".join(lines))

    def on_save():
        try:
            save_student(name_entry.get(), age_entry.get(), note_text.get("1.0", "end"))
            name_entry.delete(0, "end")
            age_entry.delete(0, "end")
            note_text.delete("1.0", "end")
            refresh_students_label()
            messagebox.showinfo("Saved", "Regjistrimi u ruajt me sukses.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    save_btn = ttk.Button(frm, text="Save", command=on_save)
    save_btn.grid(row=3, column=1, sticky="e", pady=(6,0))

    # initial load
    refresh_students_label()

    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    return root

if __name__ == "__main__":
    init_db()
    app = build_gui()
    app.mainloop()
# ...existing code...