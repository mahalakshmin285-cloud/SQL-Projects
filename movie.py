import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
import json, os
from decimal import Decimal

BOOKINGS_FILE = "bookings.json"

# ------------------ MySQL Connection ------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Maha@",   # <-- change if needed
    database="movie_reservation"
)
cursor = db.cursor()

# ------------------ Database Functions ------------------
def get_movies():
    cursor.execute("SELECT movie_id, name, price, seats FROM movies")
    return cursor.fetchall()

def save_booking_json(booking):
    bookings = []
    if os.path.exists(BOOKINGS_FILE):
        try:
            with open(BOOKINGS_FILE, "r") as f:
                bookings = json.load(f)
        except json.JSONDecodeError:
            bookings = []
    bookings.append(booking)
    with open(BOOKINGS_FILE, "w") as f:
        json.dump(bookings, f, indent=4)

def get_bookings():
    cursor.execute("""
        SELECT b.customer_name, m.name, b.seats, b.total, b.booking_date
        FROM bookings b
        JOIN movies m ON b.movie_id = m.movie_id
    """)
    return cursor.fetchall()

# ------------------ Main Application ------------------
class MovieTicketApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Movie Ticket Reservation System")
        self.root.geometry("800x500")
        self.root.config(bg="#2b2b52")

        title = tk.Label(root, text="🎟️ Movie Ticket Reservation System",
                         font=("Helvetica", 20, "bold"),
                         bg="#2b2b52", fg="white")
        title.pack(pady=10)

        # Load movies
        self.movies = get_movies()

        # Booking frame
        frame = tk.Frame(root, bg="#40407a", bd=5, relief=tk.RIDGE)
        frame.pack(pady=20, padx=20, fill="x")

        tk.Label(frame, text="Select Movie:", bg="#40407a", fg="white", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10)
        self.movie_var = tk.StringVar()
        self.movie_combo = ttk.Combobox(frame, textvariable=self.movie_var, state="readonly", font=("Arial", 12))
        self.movie_combo['values'] = [f"{m[1]} (Seats: {m[3]})" for m in self.movies if m[3] > 0]
        self.movie_combo.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(frame, text="Customer Name:", bg="#40407a", fg="white", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10)
        self.name_entry = tk.Entry(frame, font=("Arial", 12))
        self.name_entry.grid(row=1, column=1, padx=10, pady=10)

        tk.Label(frame, text="No. of Tickets:", bg="#40407a", fg="white", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=10)
        self.seats_entry = tk.Entry(frame, font=("Arial", 12))
        self.seats_entry.grid(row=2, column=1, padx=10, pady=10)

        # Buttons
        btn_frame = tk.Frame(root, bg="#2b2b52")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Book Ticket", font=("Arial", 12, "bold"), bg="#32ff7e",
                  command=self.book_ticket).grid(row=0, column=0, padx=15)
        tk.Button(btn_frame, text="View Bookings", font=("Arial", 12, "bold"), bg="#18dcff",
                  command=self.view_bookings).grid(row=0, column=1, padx=15)
        tk.Button(btn_frame, text="Exit", font=("Arial", 12, "bold"), bg="#ff3838",
                  command=root.quit).grid(row=0, column=2, padx=15)

    def book_ticket(self):
        name = self.name_entry.get()
        movie = self.movie_var.get()
        tickets = self.seats_entry.get()

        if not name or not movie or not tickets.isdigit():
            messagebox.showerror("Error", "Please fill all fields correctly!")
            return

        tickets = int(tickets)
        selected_movie = next((m for m in self.movies if f"{m[1]} (Seats: {m[3]})" == movie), None)
        if not selected_movie:
            messagebox.showerror("Error", "Movie not found or sold out!")
            return

        movie_id, movie_name, price, available_seats = selected_movie
        price = float(price)

        if tickets > available_seats:
            messagebox.showerror("Error", f"Only {available_seats} seats available!")
            return

        total = price * tickets
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Save to JSON backup
        save_booking_json({
            "name": name,
            "movie": movie_name,
            "tickets": tickets,
            "total": float(total),
            "booking_date": booking_date
        })

        # Save to MySQL with exact column name 'total'
        cursor.execute(
            "INSERT INTO bookings (customer_name, movie_id, seats, total, booking_date) VALUES (%s, %s, %s, %s, %s)",
            (name, movie_id, tickets, total, booking_date)
        )

        # Update seats
        cursor.execute(
            "UPDATE movies SET seats = seats - %s WHERE movie_id = %s",
            (tickets, movie_id)
        )
        db.commit()

        messagebox.showinfo("Booking Confirmed",
                            f"🎉 Booking Successful!\n\nMovie: {movie_name}\nTickets: {tickets}\nTotal: ₹{total}")

        self.name_entry.delete(0, tk.END)
        self.seats_entry.delete(0, tk.END)
        self.movie_combo.set("")

        self.movies = get_movies()
        self.movie_combo['values'] = [f"{m[1]} (Seats: {m[3]})" for m in self.movies if m[3] > 0]

    def view_bookings(self):
        bookings = get_bookings()
        if not bookings:
            messagebox.showinfo("Bookings", "No bookings found!")
            return

        view_win = tk.Toplevel(self.root)
        view_win.title("All Bookings")
        view_win.geometry("700x400")
        view_win.config(bg="#40407a")

        cols = ("Name", "Movie", "Seats", "Total", "Booking Date")
        tree = ttk.Treeview(view_win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")
        for b in bookings:
            b = tuple(float(x) if isinstance(x, Decimal) else x for x in b)
            tree.insert("", tk.END, values=b)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieTicketApp(root)
    root.mainloop()
