# main_app.py

import customtkinter as ctk
from tkinter import messagebox
import pandas as pd
import os
import subprocess
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import utils

# Setup
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

app = ctk.CTk()
app.title("Python Restaurant")
app.geometry("800x650")

# Global Order List
order = []

# Customer Info Frame
info_frame = ctk.CTkFrame(app)
info_frame.pack(pady=10)

ctk.CTkLabel(info_frame, text="Customer Name:").grid(row=0, column=0, padx=10, pady=5)
customer_name_var = ctk.StringVar()
ctk.CTkEntry(info_frame, textvariable=customer_name_var).grid(row=0, column=1, padx=10, pady=5)

ctk.CTkLabel(info_frame, text="Payment Mode:").grid(row=0, column=2, padx=10)
payment_mode = ctk.CTkOptionMenu(info_frame, values=["Cash", "Card", "UPI"])
payment_mode.set("Cash")
payment_mode.grid(row=0, column=3, padx=10)

tax_switch = ctk.CTkCheckBox(info_frame, text="Apply Tax (5%)")
tax_switch.grid(row=1, column=0, padx=10, pady=5)
discount_switch = ctk.CTkCheckBox(info_frame, text="Apply Discount (10%)")
discount_switch.grid(row=1, column=1, padx=10, pady=5)

# Order Input Frame
input_frame = ctk.CTkFrame(app)
input_frame.pack(pady=10)

ctk.CTkLabel(input_frame, text="Select Item:").grid(row=0, column=0, padx=10)
item_option = ctk.CTkOptionMenu(input_frame, values=list(utils.menu.keys()))
item_option.set("pizza")
item_option.grid(row=0, column=1, padx=10)

ctk.CTkLabel(input_frame, text="Quantity:").grid(row=0, column=2, padx=10)
qty_var = ctk.IntVar(value=1)
ctk.CTkEntry(input_frame, textvariable=qty_var, width=50).grid(row=0, column=3, padx=10)

# Receipt Box
receipt_box = ctk.CTkTextbox(app, height=200, font=("Courier", 12))
receipt_box.pack(pady=10, padx=20, fill="both")
receipt_box.insert("end", "---- Receipt Preview ----\n")
receipt_box.configure(state="disabled")

# Order Logic
def place_order():
    item = item_option.get()
    qty = qty_var.get()
    if item in utils.menu and qty > 0:
        price = utils.menu[item] * qty
        order.append({"item": item, "qty": qty, "price": price})
        receipt_box.configure(state="normal")
        receipt_box.insert("end", f"{item} x{qty} = ₹{price}\n")
        receipt_box.configure(state="disabled")
    else:
        messagebox.showwarning("Invalid", "Check item or quantity")

def generate_receipt():
    if not order:
        messagebox.showwarning("No Items", "No items in order")
        return

    name = customer_name_var.get().strip() or "Customer"
    mode = payment_mode.get()
    total, timestamp = utils.save_order(order, name, mode, tax_switch.get(), discount_switch.get())

    # Save to Kitchen Queue
    kitchen_df = pd.DataFrame([{
        "Customer": name,
        "Item": item['item'],
        "Qty": item['qty'],
        "Status": "Pending"
    } for item in order])
    existing = utils.load_queue()
    updated = pd.concat([existing, kitchen_df], ignore_index=True)
    utils.save_queue(updated)

    # Show in Textbox
    receipt_box.configure(state="normal")
    receipt_box.insert("end", "\n--- Receipt ---\n")
    receipt_box.insert("end", f"Customer: {name}\n")
    receipt_box.insert("end", f"Payment: {mode}\n")
    if tax_switch.get():
        receipt_box.insert("end", "Tax: ✔  (5%)\n")
    if discount_switch.get():
        receipt_box.insert("end", "Discount: ✔ (10%)\n")
    receipt_box.insert("end", f"Total: ₹{total:.2f}\n")
    receipt_box.insert("end", f"Time: {timestamp}\n")
    receipt_box.insert("end", "------------------\n")
    receipt_box.configure(state="disabled")

    # Save as PDF
    os.makedirs("receipts", exist_ok=True)
    filename = f"receipts/receipt_{name}_{timestamp.replace(':', '-').replace(' ', '_')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Python Restaurant Receipt")

    y -= 30
    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Customer: {name}")
    y -= 20
    c.drawString(50, y, f"Payment Mode: {mode}")
    if tax_switch.get():
        y -= 20
        c.drawString(50, y, "Tax Applied: Yes (5%)")
    if discount_switch.get():
        y -= 20
        c.drawString(50, y, "Discount Applied: Yes (10%)")
    y -= 20
    c.drawString(50, y, f"Total: ₹{total:.2f}")
    y -= 20
    c.drawString(50, y, f"Time: {timestamp}")

    y -= 40
    c.drawString(50, y, "--- Items ---")
    y -= 20
    for item in order:
        c.drawString(50, y, f"{item['item']} x{item['qty']} = ₹{item['price']}")
        y -= 20

    c.save()
    messagebox.showinfo("Receipt Saved", f"PDF receipt saved in:\n{filename}")

# Button Frame
button_frame = ctk.CTkFrame(app)
button_frame.pack(pady=10)

ctk.CTkButton(button_frame, text="Add Item", command=place_order, width=120).grid(row=0, column=0, padx=10)
ctk.CTkButton(button_frame, text="Place Order", command=generate_receipt, width=120).grid(row=0, column=1, padx=10)
ctk.CTkButton(button_frame, text="Open Admin Panel", command=lambda: subprocess.Popen(["python", "admin_panel.py"]), width=150).grid(row=1, column=0, columnspan=2, pady=10)
ctk.CTkButton(button_frame, text="Open Kitchen View", command=lambda: subprocess.Popen(["python", "order_queue.py"]), width=150).grid(row=2, column=0, columnspan=2)

app.mainloop()
