# admin_panel.py

import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkcalendar import DateEntry
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import utils
from dateutil.parser import parse as date_parse

# --- THEME MATCH --- #
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

def open_admin_panel():
    df = utils.load_orders()

    if df.empty or "Timestamp" not in df.columns:
        messagebox.showinfo("No Data", "No order data available.")
        return

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df.dropna(subset=["Timestamp"], inplace=True)

    admin = ctk.CTk()
    admin.title("Admin Panel")
    admin.geometry("1000x700")

    # --- FILTER FRAME --- #
    filter_frame = ctk.CTkFrame(admin)
    filter_frame.pack(pady=10, padx=10, fill="x")

    ctk.CTkLabel(filter_frame, text="From:").grid(row=0, column=0, padx=5)
    from_date = DateEntry(filter_frame, width=12, background='darkblue', foreground='white')
    from_date.grid(row=0, column=1, padx=5)

    ctk.CTkLabel(filter_frame, text="To:").grid(row=0, column=2, padx=5)
    to_date = DateEntry(filter_frame, width=12, background='darkblue', foreground='white')
    to_date.grid(row=0, column=3, padx=5)

    # AUTO-FILTER TODAY'S DATE ON LOAD
    today = datetime.today().date()
    filtered_data = df[df["Timestamp"].dt.date == today].copy()

    def display_table(data):
        order_view.configure(state="normal")
        order_view.delete("1.0", "end")
        if data.empty:
            order_view.insert("end", "No records found.")
        else:
            order_view.insert("end", data.to_string(index=False))
        order_view.configure(state="disabled")

    def filter_data():
        nonlocal filtered_data
        try:
            start = date_parse(from_date.get())
            end = date_parse(to_date.get()).replace(hour=23, minute=59, second=59)

            filtered_data = utils.load_orders()
            filtered_data["Timestamp"] = pd.to_datetime(filtered_data["Timestamp"], errors="coerce")
            filtered_data.dropna(subset=["Timestamp"], inplace=True)

            filtered_data = filtered_data[
                (filtered_data["Timestamp"] >= start) &
                (filtered_data["Timestamp"] <= end)
            ]
            display_table(filtered_data)
        except Exception as e:
            messagebox.showerror("Filter Error", f"Failed to apply filter:\n{e}")

    def export_data(data):
        file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if file:
            data.to_csv(file, index=False)
            messagebox.showinfo("Exported", "Data exported successfully.")

    ctk.CTkButton(filter_frame, text="Apply Filter", command=filter_data).grid(row=0, column=4, padx=10)
    ctk.CTkButton(filter_frame, text="Export Filtered", command=lambda: export_data(filtered_data)).grid(row=0, column=5, padx=10)

    # --- MONTHLY EXPORT --- #
    month_frame = ctk.CTkFrame(admin)
    month_frame.pack(pady=10)

    def export_month(month_num):
        data = utils.load_orders()
        data["Timestamp"] = pd.to_datetime(data["Timestamp"], errors="coerce")
        data.dropna(subset=["Timestamp"], inplace=True)
        month_data = data[data["Timestamp"].dt.month == month_num]
        export_data(month_data)

    for i, month in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
        ctk.CTkButton(month_frame, text=month, width=60,
                      command=lambda m=i+1: export_month(m)).grid(row=0, column=i, padx=2)

    # --- TABLE FRAME --- #
    table_frame = ctk.CTkFrame(admin)
    table_frame.pack(fill="both", expand=True, padx=10, pady=10)

    order_view = ctk.CTkTextbox(table_frame)
    order_view.pack(fill="both", expand=True, padx=5, pady=5)

    display_table(filtered_data)

    # --- CHART --- #
    chart_frame = ctk.CTkFrame(admin)
    chart_frame.pack(pady=10, fill="both", expand=True)

    def show_chart():
        try:
            full_data = utils.load_orders()
            full_data["Timestamp"] = pd.to_datetime(full_data["Timestamp"], errors='coerce')
            full_data.dropna(subset=["Timestamp"], inplace=True)

            sales = full_data.groupby(full_data["Timestamp"].dt.date)["Total"].sum()
            if sales.empty:
                messagebox.showinfo("No Data", "No data to chart.")
                return

            for widget in chart_frame.winfo_children():
                widget.destroy()

            fig, ax = plt.subplots(figsize=(6, 3))
            sales.plot(kind="bar", ax=ax, color="skyblue")
            ax.set_title("Daily Sales")
            ax.set_ylabel("Revenue ₹")
            ax.set_xlabel("Date")
            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, master=chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except Exception as e:
            messagebox.showerror("Chart Error", str(e))

    ctk.CTkButton(admin, text="Show Sales Chart", command=show_chart).pack(pady=5)

    admin.mainloop()


if __name__ == "__main__":
    open_admin_panel()
