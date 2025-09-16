import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext, ttk
import pandas as pd
import os
from datetime import datetime

PRODUCT_FILE = "products.xlsx"
BILL_DIR = "bills"

class RetailBillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Retail Billing Software")
        self.root.geometry("1000x600")
        self.root.configure(bg="#282c34")

        self.cart = []
        self.total_amount = 0
        self.bill_number = 1
        self.product_df = self.load_products()

        # ========== Customer Info ==========
        tk.Label(root, text="Customer Name", bg="#282c34", fg="white", font=("Arial", 10, "bold")).place(x=10, y=20)
        self.cust_name = tk.Entry(root, width=30)
        self.cust_name.place(x=140, y=20)

        tk.Label(root, text="Contact", bg="#282c34", fg="white", font=("Arial", 10, "bold")).place(x=450, y=20)
        self.cust_contact = tk.Entry(root, width=20)
        self.cust_contact.place(x=520, y=20)

        # ========== Product Entry ==========
        tk.Label(root, text="Product Serial No", bg="#282c34", fg="lightgreen", font=("Arial", 10, "bold")).place(x=10, y=60)
        self.serial_entry = tk.Entry(root, width=20)
        self.serial_entry.place(x=140, y=60)

        tk.Label(root, text="Quantity (kg)", bg="#282c34", fg="lightgreen", font=("Arial", 10, "bold")).place(x=370, y=60)
        self.qty_entry = tk.Entry(root, width=10)
        self.qty_entry.place(x=470, y=60)

        tk.Button(root, text="Add Item", command=self.add_item, bg="lime", width=15).place(x=600, y=55)

        # ========== Product Search ==========
        tk.Label(root, text="Search Product", bg="#282c34", fg="white", font=("Arial", 10)).place(x=10, y=100)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(root, textvariable=self.search_var, width=25)
        self.search_entry.place(x=140, y=100)
        self.search_entry.bind('<KeyRelease>', self.update_product_list)

        self.product_listbox = tk.Listbox(root, height=6, width=40)
        self.product_listbox.place(x=140, y=130)
        self.product_listbox.bind("<<ListboxSelect>>", self.select_product_from_list)

        # ========== Bill Display ==========
        self.bill_area = scrolledtext.ScrolledText(root, width=100, height=22)
        self.bill_area.place(x=10, y=200)
        self.init_bill()

        # ========== Bottom Buttons ==========
        tk.Button(root, text="Save Bill", command=self.save_bill, bg="#00aaff", fg="white", width=15).place(x=200, y=550)
        tk.Button(root, text="Exit", command=root.quit, bg="red", fg="white", width=15).place(x=400, y=550)

        # ========== F1 Key Options ==========
        root.bind("<F1>", self.handle_f1_menu)

        # ========== Keyboard Shortcuts ==========
        root.bind("<Shift-Return>", lambda e: self.save_bill())       # Shift + Enter
        self.qty_entry.bind("<Return>", lambda e: self.add_item())    # Enter in Qty field to Add
        root.bind("<Escape>", lambda e: root.quit())                  # Esc to Exit

    def load_products(self):
        try:
            return pd.read_excel(PRODUCT_FILE)
        except Exception as e:
            messagebox.showerror("Error", f"Could not read {PRODUCT_FILE}\n{e}")
            return pd.DataFrame()

    def update_product_list(self, event=None):
        search_term = self.search_var.get().lower()
        self.product_listbox.delete(0, tk.END)
        if search_term:
            matches = self.product_df[self.product_df['Name'].str.lower().str.contains(search_term)]
            for _, row in matches.iterrows():
                self.product_listbox.insert(tk.END, f"{row['Serial']} - {row['Name']}")

    def select_product_from_list(self, event=None):
        selection = self.product_listbox.curselection()
        if selection:
            item_text = self.product_listbox.get(selection[0])
            serial = item_text.split(' - ')[0]
            self.serial_entry.delete(0, tk.END)
            self.serial_entry.insert(0, serial)

    def init_bill(self):
        self.bill_area.delete(1.0, tk.END)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.bill_area.insert(tk.END, f"\tRETAIL SHOP BILL\n")
        self.bill_area.insert(tk.END, f"Date & Time: {now}\n")
        self.bill_area.insert(tk.END, f"Customer: __________\nContact: __________\n")
        self.bill_area.insert(tk.END, "-"*80 + "\n")
        self.bill_area.insert(tk.END, "Product\t\tQty(kg)\tRate\tAmount\n")
        self.bill_area.insert(tk.END, "-"*80 + "\n")

    def update_product_quantity(self, serial, qty_used):
        idx = self.product_df[self.product_df['Serial'] == serial].index
        if not idx.empty:
            self.product_df.at[idx[0], 'AvailableQty'] -= qty_used
            self.product_df.to_excel(PRODUCT_FILE, index=False)

    def add_item(self):
        serial = self.serial_entry.get().strip()
        qty_str = self.qty_entry.get().strip()

        if not serial or not qty_str:
            messagebox.showwarning("Input Error", "Please enter both Serial No and Quantity.")
            return

        try:
            qty = float(qty_str)
            if qty <= 0:
                raise ValueError
        except:
            messagebox.showerror("Quantity Error", "Quantity must be a positive number.")
            return

        df = self.product_df
        if serial not in df['Serial'].astype(str).values:
            messagebox.showerror("Not Found", f"No product with serial {serial}")
            return

        row = df[df['Serial'].astype(str) == serial].iloc[0]
        name = row['Name']
        price = row['PricePerKg']
        available = row['AvailableQty']

        if qty > available:
            messagebox.showwarning("Stock Low", f"Only {available} kg available.")
            return

        amount = round(qty * price, 2)
        self.cart.append((name, qty, price, amount))
        self.total_amount += amount

        self.bill_area.insert(tk.END, f"{name}\t\t{qty}kg\t{price}\t{amount}\n")
        self.serial_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)

        self.update_product_quantity(row['Serial'], qty)

    def save_bill(self):
        if not self.cust_name.get().strip() or not self.cust_contact.get().strip():
            messagebox.showwarning("Missing Info", "Please enter customer name and contact.")
            return

        if not self.cart:
            messagebox.showwarning("Empty Cart", "No items to save in the bill.")
            return

        if not os.path.exists(BILL_DIR):
            os.makedirs(BILL_DIR)

        now = datetime.now()
        date_time = now.strftime("%Y-%m-%d %H-%M-%S")
        filename = f"{BILL_DIR}/Bill-{self.bill_number}.txt"

        with open(filename, "w") as f:
            f.write("=========== Retail Bill ===========\n")
            f.write(f"Bill Number: {self.bill_number}\n")
            f.write(f"Date/Time: {date_time}\n")
            f.write(f"Customer Name: {self.cust_name.get()}\n")
            f.write(f"Contact: {self.cust_contact.get()}\n")
            f.write("===================================\n")
            f.write("Item\t\tQty\tPrice\tAmount\n")
            f.write("===================================\n")
            for name, qty, price, amount in self.cart:
                f.write(f"{name}\t\t{qty}kg\t{price}\t{amount}\n")
            f.write("-----------------------------------\n")
            f.write(f"Total:\t\t\t\t{self.total_amount:.2f}\n")
            f.write("===================================\n")

        messagebox.showinfo("Bill Saved", f"Bill No {self.bill_number} saved successfully!")
        self.bill_number += 1
        self.cart.clear()
        self.total_amount = 0
        self.init_bill()

    def handle_f1_menu(self, event=None):
        choice = simpledialog.askstring("F1 Options", "Enter 1 for Bills or 2 for Stock")
        if choice == "1":
            self.show_bill_history()
        elif choice == "2":
            self.show_stock_status()

    def show_bill_history(self):
        if not os.path.exists(BILL_DIR):
            messagebox.showinfo("Info", "No bill history found.")
            return
        bills = os.listdir(BILL_DIR)
        history = "\n".join(bills)
        messagebox.showinfo("Bill History", f"Existing Bills:\n{history}")

    def show_stock_status(self):
        df = self.load_products()
        status = "\n".join([f"{row['Name']}: {row['AvailableQty']} kg" for _, row in df.iterrows()])
        messagebox.showinfo("Stock Status", status)

if __name__ == "__main__":
    root = tk.Tk()
    app = RetailBillingApp(root)
    root.mainloop()
