import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error

# ==========================================
# DATABASE CONFIGURATION
# ==========================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ResetPassword123!', 
    'database': 'PhoneDirectoryDB'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        messagebox.showerror("Database Error", f"Failed to connect to database:\n{e}")
        return None

# ==========================================
# MAIN APPLICATION CLASS
# ==========================================
class PhoneDirectoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Contacts & Call Log Manager")
        self.root.geometry("900x600")
        self.root.configure(bg="#f4f4f9")
        
        # Apply a modern theme
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TLabel", background="#f4f4f9", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=5)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        
        self.current_user_id = None
        self.build_login_screen()

    # ------------------------------------------
    # LOGIN SCREEN
    # ------------------------------------------
    def build_login_screen(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#ffffff", padx=40, pady=40, relief="raised", bd=2)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(frame, text="System Login", font=("Segoe UI", 18, "bold"), bg="#ffffff").pack(pady=(0, 20))
        
        tk.Label(frame, text="Username:", bg="#ffffff").pack(anchor="w")
        self.username_entry = ttk.Entry(frame, width=30)
        self.username_entry.pack(pady=5)
        
        tk.Label(frame, text="Password:", bg="#ffffff").pack(anchor="w")
        self.password_entry = ttk.Entry(frame, width=30, show="*")
        self.password_entry.pack(pady=5)
        
        ttk.Button(frame, text="Login", command=self.authenticate).pack(pady=(20, 5), fill="x")
        ttk.Button(frame, text="Create Account", command=self.build_register_screen).pack(pady=5, fill="x")
        
        # --- ADD THIS LINE HERE ---
        tk.Label(self.root, text="Designed by Rehan", bg="#f4f4f9", fg="#888888", font=("Segoe UI", 9, "italic")).place(relx=0.5, rely=0.95, anchor="center")
    def authenticate(self):
        username = self.username_entry.get()
        
        conn = get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM AppUsers WHERE username = %s AND account_status = 'Active'"
        cursor.execute(query, (username,))
        user = cursor.fetchone()
        
        conn.close()
        
        if user:
            self.current_user_id = user['user_id']
            messagebox.showinfo("Login Success", f"Welcome, {user['full_name']}!")
            self.build_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid username or inactive account.")

    # ------------------------------------------
    # REGISTRATION SCREEN & LOGIC
    # ------------------------------------------
    def build_register_screen(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#ffffff", padx=40, pady=40, relief="raised", bd=2)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(frame, text="Create New Account", font=("Segoe UI", 18, "bold"), bg="#ffffff").pack(pady=(0, 20))
        
        fields = ["Full Name", "Email", "Username", "Password"]
        self.reg_entries = {}
        
        for field in fields:
            tk.Label(frame, text=f"{field}:", bg="#ffffff").pack(anchor="w")
            show_char = "*" if field == "Password" else ""
            ent = ttk.Entry(frame, width=30, show=show_char)
            ent.pack(pady=5)
            self.reg_entries[field] = ent
            
        ttk.Button(frame, text="Sign Up", command=self.register_user).pack(pady=(20, 5), fill="x")
        ttk.Button(frame, text="Back to Login", command=self.build_login_screen).pack(pady=5, fill="x")

    def register_user(self):
        full_name = self.reg_entries["Full Name"].get()
        email = self.reg_entries["Email"].get()
        username = self.reg_entries["Username"].get()
        password = self.reg_entries["Password"].get()
        
        if not all([full_name, email, username, password]):
            messagebox.showerror("Error", "All fields are required!")
            return
            
        conn = get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        
        try:
            query = """
                INSERT INTO AppUsers (username, email, password_hash, full_name, role) 
                VALUES (%s, %s, %s, %s, 'User')
            """
            cursor.execute(query, (username, email, password, full_name))
            conn.commit()
            
            messagebox.showinfo("Success", "Account created successfully! You can now log in.")
            self.build_login_screen() 
            
        except Error as e:
            if e.errno == 1062: 
                messagebox.showerror("Error", "That Username or Email already exists!")
            else:
                messagebox.showerror("Database Error", str(e))
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------
    # MAIN DASHBOARD
    # ------------------------------------------
    def build_dashboard(self):
        self.clear_window()
        
        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill="x", side="top")
        tk.Label(header, text="Smart Phone Directory", font=("Segoe UI", 16, "bold"), fg="white", bg="#2c3e50").pack(side="left", padx=20, pady=15)
        ttk.Button(header, text="Logout", command=self.build_login_screen).pack(side="right", padx=20, pady=15)

        left_panel = tk.Frame(self.root, bg="#f4f4f9", width=250)
        left_panel.pack(side="left", fill="y", padx=10, pady=10)
        
        ttk.Button(left_panel, text="➕ Add New Contact", command=self.open_add_contact_window).pack(fill="x", pady=5)
        ttk.Button(left_panel, text="🗑️ Delete Selected", command=self.delete_contact).pack(fill="x", pady=5)
        
        stats_frame = ttk.LabelFrame(left_panel, text="Dashboard Stats")
        stats_frame.pack(fill="x", pady=20, ipady=10)
        self.total_contacts_lbl = ttk.Label(stats_frame, text="Total Contacts: 0")
        self.total_contacts_lbl.pack(pady=5)

        right_panel = tk.Frame(self.root, bg="#f4f4f9")
        right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        search_frame = tk.Frame(right_panel, bg="#f4f4f9")
        search_frame.pack(fill="x", pady=(0, 10))
        ttk.Label(search_frame, text="Search Name/Phone:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.load_contacts) 
        ttk.Entry(search_frame, textvariable=self.search_var, width=40).pack(side="left", padx=10)

        # ---------------------------------------------------------
        # NEW: Treeview Setup with a Hidden ID Column
        # ---------------------------------------------------------
        columns = ("DB_ID", "S.No", "First Name", "Last Name", "Phone", "City")
        self.tree = ttk.Treeview(right_panel, columns=columns, 
                                 displaycolumns=("S.No", "First Name", "Last Name", "Phone", "City"), 
                                 show="headings", selectmode="browse")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")
            
        # Hide the database ID column and shrink the Serial Number column
       # Hide the database ID column and shrink the Serial Number column
        self.tree.column("DB_ID", width=0, stretch=tk.NO) 
        self.tree.column("S.No", width=50) 
        
        self.tree.pack(fill="both", expand=True)
        self.load_contacts()

        # --- ADD THIS LINE HERE ---
        tk.Label(self.root, text="Designed by Rehan", bg="#f4f4f9", fg="#888888", font=("Segoe UI", 9, "italic")).place(relx=0.5, rely=0.95, anchor="center")
    # ------------------------------------------
    # CRUD OPERATIONS
    # ------------------------------------------
    def load_contacts(self, *args):
        # Clear existing tree data
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        search_term = self.search_var.get()
        conn = get_db_connection()
        if not conn: return
        
        cursor = conn.cursor(dictionary=True)
        
        # ---------------------------------------------------------
        # THE FIX: Added "user_id = %s" to ensure privacy
        # ---------------------------------------------------------
        if search_term:
            query = """
                SELECT contact_id, first_name, last_name, phone_number, city 
                FROM Contacts 
                WHERE user_id = %s AND (first_name LIKE %s OR last_name LIKE %s OR phone_number LIKE %s)
            """
            search_pattern = f"%{search_term}%"
            # Pass the current_user_id as the first parameter
            cursor.execute(query, (self.current_user_id, search_pattern, search_pattern, search_pattern))
        else:
            query = "SELECT contact_id, first_name, last_name, phone_number, city FROM Contacts WHERE user_id = %s"
            # Pass the current_user_id to filter the normal view
            cursor.execute(query, (self.current_user_id,))
            
        contacts = cursor.fetchall()
        
        # ---------------------------------------------------------
        # NEW: Serial Number Generator
        # ---------------------------------------------------------
        serial_no = 1  # Start the visual counter at 1
        
        for c in contacts:
            # Insert the hidden contact_id FIRST, then the serial_no, then the data
            self.tree.insert("", "end", values=(
                c['contact_id'], 
                serial_no, 
                c['first_name'], 
                c['last_name'], 
                c['phone_number'], 
                c['city']
            ))
            serial_no += 1  # Increment the counter for the next row
            
        # FIX: Also update the Stats panel to only count this specific user's contacts
        cursor.execute("SELECT COUNT(*) AS total FROM Contacts WHERE user_id = %s", (self.current_user_id,))
        total = cursor.fetchone()['total']
        self.total_contacts_lbl.config(text=f"Total Contacts: {total}")
        
        conn.close()

    def open_add_contact_window(self):
        window = tk.Toplevel(self.root)
        window.title("Add New Contact")
        window.geometry("300x350")
        
        fields = ["First Name", "Last Name", "Phone Number", "City"]
        entries = {}
        
        for i, field in enumerate(fields):
            ttk.Label(window, text=field).pack(pady=(10, 0))
            ent = ttk.Entry(window, width=30)
            ent.pack(pady=2)
            entries[field] = ent
            
        def save_contact():
            fname = entries["First Name"].get()
            lname = entries["Last Name"].get()
            phone = entries["Phone Number"].get()
            city = entries["City"].get()
            
            if not fname or not phone:
                messagebox.showerror("Error", "First Name and Phone are required!")
                return
                
            conn = get_db_connection()
            if not conn: return
            cursor = conn.cursor()
            
            try:
                query = "INSERT INTO Contacts (user_id, first_name, last_name, phone_number, city) VALUES (%s, %s, %s, %s, %s)"
                cursor.execute(query, (self.current_user_id, fname, lname, phone, city))
                conn.commit()
                messagebox.showinfo("Success", "Contact added successfully!")
                window.destroy()
                self.load_contacts()
            except Error as e:
                messagebox.showerror("Database Error", str(e))
            finally:
                conn.close()

        ttk.Button(window, text="Save Contact", command=save_contact).pack(pady=20)

    def delete_contact(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a contact to delete.")
            return
            
        contact_id = self.tree.item(selected_item)['values'][0]
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this contact?")
        if confirm:
            conn = get_db_connection()
            if not conn: return
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM Contacts WHERE contact_id = %s", (contact_id,))
                conn.commit()
                self.load_contacts()
            except Error as e:
                messagebox.showerror("Error", str(e))
            finally:
                conn.close()

    # ------------------------------------------
    # UTILITIES
    # ------------------------------------------
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

# ==========================================
# APPLICATION ENTRY POINT
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = PhoneDirectoryApp(root)
    root.mainloop()