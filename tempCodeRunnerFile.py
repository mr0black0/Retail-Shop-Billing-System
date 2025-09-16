import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import os
import datetime

# Globals
cart = []
products = {}
bill_no = 1

# Load Products
def load_products():
    global products
    try:
        df = pd.read_excel("products.xlsx")
        for _, row in df.iterrows():
            products[row["Serial No"]] = {
                "name": row["Product Name"],
                "price": row["Price Per Kg"],
                "qty": row["Available Qty (Kg)"]
            }
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load products: {e}")

# Update Excel

def update_excel():
    try:
        data = []
        for sn, info in products.items():
            data.append({
                "Serial No": sn,
                "Product Name": info["name"],
                "Price Per Kg": info["price"],
                "Available Qty (Kg)": info["qty"]
            })
        df = pd.DataFrame(data)
        df.to_excel("products.xlsx", index=False)
    except Exception as e:
        messagebox.showerror("Excel Error", str(e))

# Add to Cart

def add_to_cart():
    try:
        sn = int(sn_var.get())
        qty = float(qty_var.get())
        if sn in products:
            if qty <= 0:
                messagebox.showwarning("Invalid", "Quantity must be positive.")
                return
            if qty > products[sn]["qty"]:
                messagebox.showwarning("Stock Low", "Not enough stock available.")
                return
            name = products[sn]["name"]
            price = products[sn]["price"]
            cart.append((sn, name, price, qty))
            products[sn]["qty"] -= qty
            update_cart_list()
        else:
            messagebox.showwarning("Not Found", "Product not found.")
    except Exception as e:
        messagebox.showerror("Add Error", str(e))

# Update Cart Display

def update_cart_list():
    cart_list.delete(0, tk.END)
    for i, item in enumerate(cart, start=1):
        cart_list.insert(tk.END, f"{i}. {item[1]} | {item[3]}kg | Rs.{item[2] * item[3]:.2f}")

# Save Bill

def save_bill():
    global bill_no
    customer = customer_var.get()
    contact = contact_var.get()
    if not customer or not contact:
        messagebox.showwarning("Missing Info", "Enter customer name and contact.")
        return
    now = datetime.datetime.now()
    filename = f"bill_{bill_no}_{now.strftime('%Y%m%d_%H%M%S')}.txt"
    try:
        with open(os.path.join("bills", filename), "w") as f:
            f.write(f"Bill No: {bill_no}\nCustomer: {customer}\nContact: {contact}\nDate: {now.strftime('%d-%m-%Y %H:%M:%S')}\n\n")
            f.write("Items:\n")
            total = 0
            for item in cart:
                f.write(f"{item[1]} - {item[3]}kg - Rs.{item[2] * item[3]:.2f}\n")
                total += item[2] * item[3]
            f.write(f"\nTotal Items: {len(cart)}\nTotal Amount: Rs.{total:.2f}")
        bill_no += 1
        messagebox.showinfo("Saved", "Bill saved successfully.")
        cart.clear()
        update_cart_list()
        update_excel()
    except Exception as e:
        messagebox.showerror("Save Error", str(e))

# GUI Setup
root = tk.Tk()
root.title("Retail Billing Software")

frame = tk.Frame(root)
frame.pack(pady=10)

# Customer info
customer_var = tk.StringVar()
contact_var = tk.StringVar()
tk.Label(frame, text="Customer Name:").grid(row=0, column=0)
tk.Entry(frame, textvariable=customer_var).grid(row=0, column=1)
tk.Label(frame, text="Contact:").grid(row=0, column=2)
tk.Entry(frame, textvariable=contact_var).grid(row=0, column=3)

# Product Entry
sn_var = tk.StringVar()
qty_var = tk.StringVar()
tk.Label(frame, text="Serial No:").grid(row=1, column=0)
tk.Entry(frame, textvariable=sn_var).grid(row=1, column=1)
tk.Label(frame, text="Quantity (Kg):").grid(row=1, column=2)
tk.Entry(frame, textvariable=qty_var).grid(row=1, column=3)
tk.Button(frame, text="Add Item", command=add_to_cart).grid(row=1, column=4, padx=5)

# Cart List
cart_list = tk.Listbox(root, width=80)
cart_list.pack(pady=10)

# Save Bill
btn_frame = tk.Frame(root)
btn_frame.pack()
tk.Button(btn_frame, text="Save Bill", command=save_bill).pack(side=tk.LEFT, padx=10)

# Run app
if not os.path.exists("bills"):
    os.mkdir("bills")
load_products()
root.mainloop()
