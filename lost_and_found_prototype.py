import os
import sqlite3
import cv2
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import *

# ---------------- DATABASE ----------------
DB_FILE = "lost_found.db"
IMG_DIR = "images"
os.makedirs(IMG_DIR, exist_ok=True)

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS lost (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,q
    location TEXT,
    img_path TEXT,
    created_at TEXT
)''')
c.execute('''CREATE TABLE IF NOT EXISTS found (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    location TEXT,
    img_path TEXT,
    created_at TEXT
)''')
conn.commit()

# ---------------- HELPERS ----------------
def save_image_from_bgr(bgr_img, prefix="img"):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(IMG_DIR, f"{prefix}_{ts}.jpg")
    cv2.imwrite(path, bgr_img)
    return path

# Custom input popup (bigger and stylish)
def custom_input(title, prompt):
    win = tb.Toplevel(root)
    win.title(title)
    win.geometry("400x200")
    win.configure(bg="#0a192f")  # dark royal blue background
    tb.Label(win, text=prompt, font=("Segoe UI", 14, "bold"),
             foreground="gold", background="#0a192f").pack(pady=20)
    entry = tb.Entry(win, font=("Segoe UI", 14))
    entry.pack(pady=10, ipadx=10, ipady=5)
    result = {"value": None}
    def submit():
        result["value"] = entry.get()
        win.destroy()
    tb.Button(win, text="✅ Submit", bootstyle=SUCCESS, command=submit).pack(pady=15)
    win.grab_set()
    win.wait_window()
    return result["value"]

# ---------------- FEATURES ----------------
def add_lost_item():
    name = custom_input("Lost Item", "Enter Item Name:")
    if not name: return
    location = custom_input("Location", "Where did you lose it?")
    if not location: return
    file_path = filedialog.askopenfilename(title="Choose Image",
                                           filetypes=[("Images","*.jpg *.png *.jpeg")])
    if not file_path: return
    img = cv2.imread(file_path)
    if img is None: return
    saved = save_image_from_bgr(img, "lost")
    c.execute("INSERT INTO lost (name,location,img_path,created_at) VALUES (?,?,?,datetime('now'))",
              (name, location, saved))
    conn.commit()
    messagebox.showinfo("Success", f"Lost item '{name}' added!")

def capture_found_item():
    name = custom_input("Found Item", "Enter Item Name:")
    if not name: return
    location = custom_input("Location", "Where did you find it?")
    if not location: return
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Error", "Camera not available")
        return
    messagebox.showinfo("Capture", "Press SPACE to capture, ESC to cancel")
    saved_path = None
    while True:
        ret, frame = cap.read()
        if not ret: break
        cv2.imshow("Capture Found Item", frame)
        k = cv2.waitKey(1) & 0xFF
        if k == 27: break
        if k == 32:
            saved_path = save_image_from_bgr(frame, "found")
            break
    cap.release()
    cv2.destroyAllWindows()
    if saved_path:
        c.execute("INSERT INTO found (name,location,img_path,created_at) VALUES (?,?,?,datetime('now'))",
                  (name, location, saved_path))
        conn.commit()
        messagebox.showinfo("Success", f"Found item '{name}' saved!")

def view_items():
    win = tb.Toplevel(root)
    win.title("Lost & Found Items")
    win.geometry("750x450")
    win.configure(bg="#0a192f")
    text = tk.Text(win, wrap=tk.WORD, font=("Segoe UI", 12),
                   bg="#0a192f", fg="white")
    text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    text.insert(tk.END, "📌 Lost Items:\n\n")
    for row in c.execute("SELECT name,location,created_at FROM lost ORDER BY created_at DESC"):
        text.insert(tk.END, f"🔴 {row[0]} (at {row[1]}) [{row[2]}]\n")
    text.insert(tk.END, "\n🔎 Found Items:\n\n")
    for row in c.execute("SELECT name,location,created_at FROM found ORDER BY created_at DESC"):
        text.insert(tk.END, f"🟢 {row[0]} (at {row[1]}) [{row[2]}]\n")
    text.config(state=tk.DISABLED)

def ar_camera_view():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Error", "Camera not available")
        return
    while True:
        ret, frame = cap.read()
        if not ret: break
        h, w, _ = frame.shape
        cv2.circle(frame, (w//2, h//2), 60, (0,215,255), 3)  # bigger golden circle
        cv2.putText(frame, "AR View", (50,60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255,215,0), 3)  # big golden text
        cv2.imshow("AR View", frame)
        if cv2.waitKey(1) & 0xFF == 27: break
    cap.release()
    cv2.destroyAllWindows()

# ---------------- UI ----------------
root = tb.Window(themename="darkly")  # dark premium theme
root.title("Lost & Found AR Tool")
root.geometry("650x550")

root.configure(bg="#0a192f")  # deep navy blue background

title = tb.Label(root,
                 text="🔍 Lost & Found AR Tool",
                 font=("Georgia", 26, "bold"),
                 foreground="gold",
                 background="#0a192f")
title.pack(pady=25)

btn_frame = tb.Frame(root, bootstyle=PRIMARY)
btn_frame.pack(pady=30)

tb.Button(btn_frame, text="➕  Add Lost Item", bootstyle=SUCCESS, width=28,
          command=add_lost_item).grid(row=0, column=0, pady=15, padx=20, ipady=10)
tb.Button(btn_frame, text="📸  Add Found Item", bootstyle=INFO, width=28,
          command=capture_found_item).grid(row=1, column=0, pady=15, padx=20, ipady=10)
tb.Button(btn_frame, text="📂  View Items", bootstyle=PRIMARY, width=28,
          command=view_items).grid(row=2, column=0, pady=15, padx=20, ipady=10)
tb.Button(btn_frame, text="🛰️  AR Camera View", bootstyle=WARNING, width=28,
          command=ar_camera_view).grid(row=3, column=0, pady=15, padx=20, ipady=10)

info = tb.Label(root,
                text="Tip: Use ESC to exit camera windows",
                font=("Segoe UI", 11),
                background="#0a192f",
                foreground="lightgray")
info.pack(pady=15)

root.mainloop()
