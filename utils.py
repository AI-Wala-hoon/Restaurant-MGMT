# utils.py

import os
import csv
from datetime import datetime
import pandas as pd

# --- Constants --- #
DATA_DIR = "data"
CSV_FILE = os.path.join(DATA_DIR, "orders.csv")
QUEUE_FILE = os.path.join(DATA_DIR, "queue.csv")

# --- Menu Items --- #
menu = {
    "pizza": 90,
    "coffee": 40,
    "burger": 50,
    "salad": 60,
    "pasta": 70,
}

# --- Ensure data folder and files exist --- #
def ensure_data_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp", "Customer", "Item", "Qty", "Subtotal", "Tax", "Discount", "Total", "Payment"])

def ensure_queue_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(QUEUE_FILE):
        with open(QUEUE_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Customer", "Item", "Qty", "Status"])

# --- Save order to CSV --- #
# Save order to CSV
def save_order(order_list, customer, payment_mode, tax_on=False, discount_on=False):
    ensure_data_file()
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    subtotal = sum(o['price'] for o in order_list)
    tax = subtotal * 0.05 if tax_on else 0
    discount = subtotal * 0.10 if discount_on else 0
    total = subtotal + tax - discount

    # Distribute tax/discount proportionally
    for o in order_list:
        item_share = o['price'] / subtotal if subtotal != 0 else 0
        item_tax = tax * item_share
        item_discount = discount * item_share
        item_total = o['price'] + item_tax - item_discount

        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                customer or "Customer",
                o['item'],
                o['qty'],
                o['price'],
                f"{item_tax:.2f}",
                f"{item_discount:.2f}",
                f"{item_total:.2f}",
                payment_mode
            ])

    return total, timestamp

# --- Load Orders --- #
def load_orders():
    ensure_data_file()
    if os.path.exists(CSV_FILE):
        return pd.read_csv(CSV_FILE)
    return pd.DataFrame(columns=["Timestamp", "Customer", "Item", "Qty", "Subtotal", "Tax", "Discount", "Total", "Payment"])

# --- Load Kitchen Queue --- #
def load_queue():
    ensure_queue_file()
    if os.path.exists(QUEUE_FILE):
        return pd.read_csv(QUEUE_FILE)
    return pd.DataFrame(columns=["Customer", "Item", "Qty", "Status"])

# --- Save Kitchen Queue --- #
def save_queue(df):
    ensure_queue_file()
    df.to_csv(QUEUE_FILE, index=False)
