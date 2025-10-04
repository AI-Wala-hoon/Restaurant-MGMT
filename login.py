# login.py
import customtkinter as ctk
from tkinter import messagebox
import subprocess

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

USERNAME = "admin"
PASSWORD = "admin123"

def validate_login():
    user = username_entry.get()
    pwd = password_entry.get()
    if user == USERNAME and pwd == PASSWORD:
        login_win.destroy()
        subprocess.Popen(["python", "main_app.py"])
    else:
        messagebox.showerror("Login Failed", "Incorrect Username or Password")

login_win = ctk.CTk()
login_win.title("Login")
login_win.geometry("300x200")

ctk.CTkLabel(login_win, text="Username").pack(pady=5)
username_entry = ctk.CTkEntry(login_win)
username_entry.pack()

ctk.CTkLabel(login_win, text="Password").pack(pady=5)
password_entry = ctk.CTkEntry(login_win, show="*")
password_entry.pack()

ctk.CTkButton(login_win, text="Login", command=validate_login).pack(pady=20)

login_win.mainloop()
