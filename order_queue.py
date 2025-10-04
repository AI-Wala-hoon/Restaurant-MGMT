import customtkinter as ctk
from tkinter import messagebox
import pandas as pd
import utils

def open_order_queue():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    win = ctk.CTk()
    win.title("Kitchen Order Queue")
    win.geometry("700x600")
    win.resizable(False, False)

    queue_text = ctk.CTkTextbox(win, font=("Consolas", 13))
    queue_text.pack(padx=10, pady=10, fill="both", expand=True)
    queue_text.configure(state="disabled")

    def refresh_queue():
        df = utils.load_queue()
        queue_text.configure(state="normal")
        queue_text.delete("1.0", ctk.END)

        if df.empty:
            queue_text.insert("end", "No orders in queue.")
        else:
            df = df.reset_index(drop=True)
            lines = []
            for i, row in df.iterrows():
                lines.append(f"#{i+1} | {row['Customer']} | {row['Item']} x{row['Qty']} | Status: {row['Status']}")
            queue_text.insert("end", "\n".join(lines))
            queue_text.insert("end", "\n\nClick 'Update Status' to cycle through statuses.")

        queue_text.configure(state="disabled")

    def update_status():
        df = utils.load_queue()
        if df.empty:
            messagebox.showinfo("Empty", "No orders to update.")
            return
        next_status = {"Pending": "Preparing", "Preparing": "Ready", "Ready": "Delivered", "Delivered": "Delivered"}
        df["Status"] = df["Status"].apply(lambda s: next_status.get(s, "Pending"))
        utils.save_queue(df)
        refresh_queue()

    # Buttons
    btn_frame = ctk.CTkFrame(win)
    btn_frame.pack(pady=5)

    ctk.CTkButton(btn_frame, text="Refresh Queue", command=refresh_queue, width=150).grid(row=0, column=0, padx=10)
    ctk.CTkButton(btn_frame, text="Update Status", command=update_status, width=150).grid(row=0, column=1, padx=10)

    refresh_queue()
    win.mainloop()

if __name__ == "__main__":
    open_order_queue()
