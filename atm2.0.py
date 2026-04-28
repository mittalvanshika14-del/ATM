from tkinter import *
from tkinter import messagebox, ttk
import pymysql
from datetime import datetime

# ---------- DATABASE CONNECTION ----------
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="",  
    database="vanshikaa"
)
cursor = conn.cursor()

# ---------- MAIN WINDOW ----------
root = Tk()
root.title("ATM SYSTEM")
root.geometry("500x500")
root.resizable(False, False)
root.configure(bg="#dfe6e9")

# ---------- HEADER ----------
header = Frame(root, bg="#636e72", bd=6, relief="ridge")
header.pack(pady=25)
Label(header, text="ATM SYSTEM", font=("Arial", 20, "bold"),
      bg="#dfe6e9", padx=50, pady=12).pack()

# ---------- UTILITY ----------
def generate_acc_no():
    cursor.execute("SELECT MAX(acc_no) FROM users")
    result = cursor.fetchone()[0]
    return result + 1 if result else 200000000000000

def simple_input(text):
    win = Toplevel(root)
    win.geometry("300x150")
    win.resizable(False, False)
    Label(win, text=text).pack(pady=10)
    ent = Entry(win)
    ent.pack(pady=5)
    val = []
    def submit():
        val.append(ent.get())
        win.destroy()
    Button(win, text="OK", command=submit).pack(pady=10)
    win.wait_window()
    return val[0]









# ---------- CREATE ACCOUNT ----------
def create_account():
    win = Toplevel(root)
    win.title("Create Account")
    win.geometry("400x420")
    win.configure(bg="#f1f2f6")
    win.resizable(False, False)
    Label(win, text="New Account", font=("Arial", 14, "bold"), bg="#f1f2f6").pack(pady=10)

    entries = {}
    fields = ["Name", "PIN", "Phone", "Bank", "DOB"]
    for field in fields:
        f = Frame(win, bg="#f1f2f6")
        f.pack(pady=6)
        Label(f, text=field, width=10, anchor="w").pack(side=LEFT)
        e = Entry(f)
        e.pack(side=LEFT)
        entries[field] = e

    def submit():
        acc_no = generate_acc_no()
        cursor.execute(
            "INSERT INTO users VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (acc_no, entries["Name"].get(), entries["PIN"].get(),
             0, entries["Phone"].get(), entries["Bank"].get(),
             entries["DOB"].get())
        )
        conn.commit()
        messagebox.showinfo("Success", f"Account Created!\nAcc No: {acc_no}")
    Button(win, text="Create", width=15, relief="raised", bd=4,
           bg="#55efc4", command=submit).pack(pady=20)

# ---------- LOGIN ----------
def login():
    win = Toplevel(root)
    win.title("Login")
    win.geometry("350x300")
    win.configure(bg="#f1f2f6")
    win.resizable(False, False)
    Label(win, text="Customer Login", font=("Arial", 14, "bold"), bg="#f1f2f6").pack(pady=15)

    Label(win, text="Account No", bg="#f1f2f6").pack()
    acc_entry = Entry(win)
    acc_entry.pack(pady=5)
    Label(win, text="PIN", bg="#f1f2f6").pack()
    pin_entry = Entry(win, show="*")
    pin_entry.pack(pady=5)

    def proceed():
        acc = acc_entry.get()
        pin = pin_entry.get()
        cursor.execute("SELECT * FROM users WHERE acc_no=%s AND pin=%s", (acc, pin))
        if cursor.fetchone():
            menu(acc)
            win.destroy()
        else:
            messagebox.showerror("Error", "Invalid Details")
    Button(win, text="Login", width=15, relief="raised", bd=4,
           bg="#74b9ff", command=proceed).pack(pady=20)

# ---------- ATM MENU ----------
def menu(acc):
    win = Toplevel(root)
    win.title("ATM Menu")
    win.geometry("420x520")
    win.configure(bg="#dfe6e9")
    win.resizable(False, False)
    frame = Frame(win, bg="#636e72", bd=5, relief="ridge")
    frame.pack(pady=20)
    Label(frame, text="ATM MENU", font=("Arial", 16, "bold"),
          bg="#dfe6e9", padx=40, pady=10).pack()

    # ---------- BALANCE ----------
    def balance():
        cursor.execute("SELECT balance FROM users WHERE acc_no=%s", (acc,))
        bal = cursor.fetchone()[0]
        messagebox.showinfo("Balance", f"Balance: {bal}")
        

    # ---------- DEPOSIT ----------
    def deposit():
        amt = int(simple_input("Enter Deposit Amount"))
        cursor.execute("UPDATE users SET balance=balance+%s WHERE acc_no=%s", (amt, acc))
        conn.commit()
        cursor.execute("SELECT name FROM users WHERE acc_no=%s", (acc,))
        name = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO transactions (acc_no,name,type,amount,date_time) VALUES (%s,%s,%s,%s,%s)",
            (acc, name, "Deposit", amt, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        balance()
        messagebox.showinfo("Done", "Thank You !!")

    # ---------- WITHDRAW ----------
    def withdraw():
        amt = int(simple_input("Enter Withdraw Amount"))
        cursor.execute("SELECT balance FROM users WHERE acc_no=%s", (acc,))
        bal = cursor.fetchone()[0]
        if amt > bal:
            messagebox.showerror("Error", "Insufficient Balance")
            return
        cursor.execute("UPDATE users SET balance=balance-%s WHERE acc_no=%s", (amt, acc))
        conn.commit()
        cursor.execute("SELECT name FROM users WHERE acc_no=%s", (acc,))
        name = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO transactions (acc_no,name,type,amount,date_time) VALUES (%s,%s,%s,%s,%s)",
            (acc, name, "Withdraw", amt, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        balance()
        messagebox.showinfo("Done", "Thank You !!")

    # ---------- TRANSFER ----------
    def transfer():
        win2 = Toplevel(win)
        win2.title("Transfer Money")
        win2.geometry("420x430")
        win2.configure(bg="#f1f2f6")
        win2.resizable(False, False)

        header = Frame(win2, bg="#636e72", bd=5, relief="ridge")
        header.pack(pady=10)
        Label(header, text="TRANSFER YOUR MONEY SECURELY",
              font=("Arial", 13, "bold"),
              bg="#dfe6e9", padx=20, pady=8).pack()

        form = Frame(win2, bg="#f1f2f6")
        form.pack(pady=15)

        Label(form, text="Sender Acc No", bg="#f1f2f6").grid(row=0, column=0, pady=6, sticky="w")
        sender_entry = Entry(form)
        sender_entry.grid(row=0, column=1, pady=6)

        Label(form, text="Receiver Acc No", bg="#f1f2f6").grid(row=1, column=0, pady=6, sticky="w")
        receiver_entry = Entry(form)
        receiver_entry.grid(row=1, column=1, pady=6)

        Label(form, text="PIN", bg="#f1f2f6").grid(row=2, column=0, pady=6, sticky="w")
        pin_entry = Entry(form, show="*")
        pin_entry.grid(row=2, column=1, pady=6)

        Label(form, text="Amount", bg="#f1f2f6").grid(row=3, column=0, pady=6, sticky="w")
        amt_entry = Entry(form)
        amt_entry.grid(row=3, column=1, pady=6)

        Label(form, text="Select Bank", bg="#f1f2f6").grid(row=4, column=0, pady=6, sticky="w")
        bank_options = ["", "PNB", "STATE", "ICICI", "BOB", "KOTAK"]
        bank_var = StringVar()
        bank_var.set(bank_options[0])
        OptionMenu(form, bank_var, *bank_options).grid(row=4, column=1, pady=6)

        def do_transfer():
            sender = sender_entry.get()
            receiver = receiver_entry.get()
            pin = pin_entry.get()
            amt = amt_entry.get()
            bank = bank_var.get()

            if bank == "":
                messagebox.showerror("Error", "Please select bank")
                return
            if not amt.isdigit():
                messagebox.showerror("Error", "Invalid Amount")
                return
            amt = int(amt)
            cursor.execute(
                "SELECT balance, name FROM users WHERE acc_no=%s AND pin=%s",
                (sender, pin)
            )
            data = cursor.fetchone()
            if not data:
                messagebox.showerror("Error", "Invalid Sender Details")
                return
            balance, name = data
            if amt > balance:
                messagebox.showerror("Error", "Insufficient Balance")
                return
            cursor.execute("UPDATE users SET balance=balance-%s WHERE acc_no=%s", (amt, sender))
            cursor.execute("UPDATE users SET balance=balance+%s WHERE acc_no=%s", (amt, receiver))
            conn.commit()
            cursor.execute(
                "INSERT INTO transactions (acc_no,name,type,amount,date_time) VALUES (%s,%s,%s,%s,%s)",
                (sender, name, f"Transfer ({bank})", amt, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
            conn.commit()
            messagebox.showinfo("Success", "Money Transferred Successfully !!")
            win2.destroy()

        btn_frame = Frame(win2, bg="#f1f2f6")
        btn_frame.pack(fill="both", expand=True, padx=10, pady=10)
        Button(btn_frame, text="Transfer", width=12, bg="#55efc4", bd=4, relief="raised",
               command=do_transfer).pack(side=LEFT, pady=10)
        Button(btn_frame, text="Back", width=12, bg="#d63031", fg="white", bd=4, relief="raised",
               command=win2.destroy).pack(side=RIGHT, pady=10)

    # ---------- CHANGE CONTACT ----------
    def change_contact():
        win2 = Toplevel(win)
        win2.title("Change Contact")
        win2.geometry("400x400")
        win2.configure(bg="#f1f2f6")
        win2.resizable(False, False)

        header = Frame(win2, bg="#636e72", bd=5, relief="ridge")
        header.pack(pady=10)
        Label(header, text="CHANGE CONTACT", font=("Arial", 14, "bold"),
              bg="#dfe6e9", padx=30, pady=8).pack()

        form = Frame(win2, bg="#f1f2f6")
        form.pack(pady=15)
        Label(form, text="Account No", bg="#f1f2f6").grid(row=0, column=0, pady=5, sticky="w")
        acc_entry = Entry(form); acc_entry.grid(row=0, column=1, pady=5)
        Label(form, text="Name", bg="#f1f2f6").grid(row=1, column=0, pady=5, sticky="w")
        name_entry = Entry(form); name_entry.grid(row=1, column=1, pady=5)
        Label(form, text="PIN", bg="#f1f2f6").grid(row=2, column=0, pady=5, sticky="w")
        pin_entry = Entry(form, show="*"); pin_entry.grid(row=2, column=1, pady=5)
        Label(form, text="Old Number", bg="#f1f2f6").grid(row=3, column=0, pady=5, sticky="w")
        old_entry = Entry(form); old_entry.grid(row=3, column=1, pady=5)
        Label(form, text="New Number", bg="#f1f2f6").grid(row=4, column=0, pady=5, sticky="w")
        new_entry = Entry(form); new_entry.grid(row=4, column=1, pady=5)
        Label(form, text="Re-enter Number", bg="#f1f2f6").grid(row=5, column=0, pady=5, sticky="w")
        re_entry = Entry(form); re_entry.grid(row=5, column=1, pady=5)

        def update_number():
            acc_no = acc_entry.get(); name = name_entry.get(); pin = pin_entry.get()
            old = old_entry.get(); new = new_entry.get(); re = re_entry.get()
            if new != re:
                messagebox.showerror("Error", "New numbers do not match"); return
            cursor.execute(
                "SELECT * FROM users WHERE acc_no=%s AND name=%s AND pin=%s AND phone=%s",
                (acc_no, name, pin, old)
            )
            if cursor.fetchone():
                cursor.execute("UPDATE users SET phone=%s WHERE acc_no=%s", (new, acc_no))
                conn.commit()
                messagebox.showinfo("Success", "Number Updated Successfully !!")
                win2.destroy()
            else:
                messagebox.showerror("Error", "Invalid Details")

        btn_frame = Frame(win2, bg="#f1f2f6")
        btn_frame.pack(fill="both", expand=True, padx=10, pady=10)
        Button(btn_frame, text="Update", width=12, bg="#55efc4", bd=4, relief="raised", command=update_number).pack(side=LEFT, pady=10)
        Button(btn_frame, text="Back", width=12, bg="#d63031", fg="white", bd=4, relief="raised", command=win2.destroy).pack(side=RIGHT, pady=10)

    # ---------- STATEMENT ----------
    def statement():
        win2 = Toplevel(win)
        win2.title("Statement")
        win2.geometry("600x350")
        win2.configure(bg="#f1f2f6")
        win2.resizable(False, False)
        header = Frame(win2, bg="#636e72", bd=5, relief="ridge"); header.pack(pady=10)
        Label(header, text="BANK STATEMENT", font=("Arial", 16, "bold"),
              bg="#dfe6e9", padx=40, pady=8).pack()
        table_frame = Frame(win2, bg="#f1f2f6", bd=3, relief="sunken"); table_frame.pack(pady=10, fill=BOTH, expand=True, padx=10)
        tree = ttk.Treeview(table_frame, columns=("Acc No","Name","Type","Amount","Date Time"), show="headings")
        for col, width in zip(["Acc No","Name","Type","Amount","Date Time"], [120,120,100,100,150]):
            tree.heading(col, text=col); tree.column(col,width=width, anchor=CENTER)
        tree.pack(fill=BOTH, expand=True)
        scroll = Scrollbar(table_frame, orient=VERTICAL, command=tree.yview)
        tree.configure(yscroll=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        cursor.execute("SELECT acc_no, name, type, amount, date_time FROM transactions WHERE acc_no=%s", (acc,))
        rows = cursor.fetchall()
        for row in rows: tree.insert("", END, values=row)

    # ---------- MENU BUTTONS ----------
    buttons = [("Balance", balance), ("Deposit", deposit), ("Withdraw", withdraw),
               ("Transfer", transfer), ("Statement", statement), ("Change Contact", change_contact)]
    for text, cmd in buttons:
        Button(win, text=text, width=22, relief="raised", bd=4, bg="#74b9ff",
               activebackground="#0984e3", command=cmd).pack(pady=8)

# ---------- MAIN WINDOW BUTTONS ----------
Button(root, text="New Account", width=20, relief="raised", bd=4,
       bg="#55efc4", command=create_account).pack(pady=20)
Button(root, text="Customer Login", width=20, relief="raised", bd=4,
       bg="#74b9ff", command=login).pack(pady=10)

root.mainloop()
