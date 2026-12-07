import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import os

DATA_FILE = "employees.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as file:
        return json.load(file)

def save_data(employees):
    with open(DATA_FILE, 'w') as file:
        json.dump(employees, file, indent=4)

class EmployeeManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("900x600")
        self.root.resizable(False, False)

        self.create_gradient_background()

        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.dept_var = tk.StringVar()
        self.salary_var = tk.StringVar()
        self.hours_var = tk.StringVar()

        self.create_widgets()
        self.display_employees()

    def create_gradient_background(self):
        self.bg_canvas = tk.Canvas(self.root, width=900, height=600, highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)

        for i in range(600):
            color = f'#{"%02x"%(200 - i//4)}{"%02x"%(230 - i//6)}ff'
            self.bg_canvas.create_line(0, i, 900, i, fill=color)

    def create_widgets(self):
        header_font = font.Font(family="Helvetica", size=10, weight="bold")

        self.bg_canvas.create_text(
            450, 30,
            text="EMPLOYEE MANAGEMENT SYSTEM",
            font=("Helvetica", 18, "bold"),
            fill="#003366"
        )

        entries = [
            ("Employee ID", self.id_var, 90),
            ("Name", self.name_var, 130),
            ("Department", self.dept_var, 170),
            ("Salary", self.salary_var, 210),
            ("Working Hours", self.hours_var, 250)
        ]

        for label, var, y in entries:
            self.bg_canvas.create_text(100, y, text=label, font=header_font, fill="white")
            entry = tk.Entry(self.root, textvariable=var)
            self.bg_canvas.create_window(320, y, window=entry, width=200)

        btn_data = [
            ("Add", self.add_employee, "green", 150),
            ("Update", self.update_employee, "red", 300),
            ("Delete", self.delete_employee, "orange", 450),
            ("Clear", self.clear_fields, "purple", 600)
        ]

        for text, cmd, color, x in btn_data:
            btn = tk.Button(self.root, text=text, command=cmd,
                            bg=color, fg="white", width=10)
            self.bg_canvas.create_window(x, 300, window=btn)

        style = ttk.Style(self.root)
        style.configure("Treeview", rowheight=28, font=("Helvetica", 10))
        style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))

        self.tree = ttk.Treeview(
            self.root,
            columns=("ID", "Name", "Dept", "Salary", "Hours"),
            show="headings"
        )

        for col in ("ID", "Name", "Dept", "Salary", "Hours"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=150)

        self.tree.bind("<ButtonRelease-1>", self.load_selected_employee)
        self.bg_canvas.create_window(450, 480, window=self.tree, width=850, height=250)

    def add_employee(self):
        emp_id = self.id_var.get().strip()
        name = self.name_var.get().strip()

        if not emp_id or not name:
            messagebox.showerror("Error", "Employee ID and Name required")
            return

        employees = load_data()
        if any(emp['id'] == emp_id for emp in employees):
            messagebox.showwarning("Warning", "Employee ID exists")
            return

        employees.append({
            "id": emp_id,
            "name": name,
            "department": self.dept_var.get(),
            "salary": self.salary_var.get(),
            "hours": self.hours_var.get()
        })

        save_data(employees)
        self.display_employees()
        self.clear_fields()

    def display_employees(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for emp in load_data():
            self.tree.insert("", "end", values=(
                emp["id"], emp["name"],
                emp["department"], emp["salary"], emp["hours"]
            ))

    def load_selected_employee(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.id_var.set(values[0])
            self.name_var.set(values[1])
            self.dept_var.set(values[2])
            self.salary_var.set(values[3])
            self.hours_var.set(values[4])

    def update_employee(self):
        emp_id = self.id_var.get()
        employees = load_data()

        for emp in employees:
            if emp["id"] == emp_id:
                emp["name"] = self.name_var.get()
                emp["department"] = self.dept_var.get()
                emp["salary"] = self.salary_var.get()
                emp["hours"] = self.hours_var.get()
                save_data(employees)
                self.display_employees()
                self.clear_fields()
                messagebox.showinfo("Updated", "Employee updated")
                return

        messagebox.showerror("Error", "Employee not found")

    def delete_employee(self):
        emp_id = self.id_var.get()
        employees = [emp for emp in load_data() if emp["id"] != emp_id]
        save_data(employees)
        self.display_employees()
        self.clear_fields()

    def clear_fields(self):
        self.id_var.set("")
        self.name_var.set("")
        self.dept_var.set("")
        self.salary_var.set("")
        self.hours_var.set("")

if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeManager(root)
    root.mainloop()
