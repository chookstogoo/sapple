import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

class AdminDashboard:
    def __init__(self, root, user_data, db_manager, logout_callback):
        self.root = root
        self.user_data = user_data
        self.db_manager = db_manager
        self.logout_callback = logout_callback
        self.PRIMARY_RED = "#DC143C"
        self.DARK_RED = "#B22222"
        self.LIGHT_RED = "#FF6B6B"
        self.WHITE = "#FFFFFF"
        self.LIGHT_GRAY = "#F8F9FA"
        self.DARK_GRAY = "#2C3E50"
        self.BORDER_GRAY = "#E0E0E0"
        self.SUCCESS_GREEN = "#27AE60"
        self.WARNING_ORANGE = "#F39C12"
        self.INFO_BLUE = "#3498DB"
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook',
                        background=self.LIGHT_GRAY,
                        borderwidth=0)
        style.configure('TNotebook.Tab',
                        padding=[20, 12],
                        font=("Segoe UI", 11, "bold"),
                        background=self.LIGHT_GRAY,
                        foreground=self.DARK_GRAY)
        style.map('TNotebook.Tab',
                  background=[('selected', self.PRIMARY_RED)],
                  foreground=[('selected', self.WHITE)])
        style.configure('Treeview',
                        background=self.WHITE,
                        foreground=self.DARK_GRAY,
                        rowheight=28,
                        fieldbackground=self.WHITE,
                        font=("Segoe UI", 10),
                        borderwidth=1)
        style.configure('Treeview.Heading',
                        background=self.PRIMARY_RED,
                        foreground=self.WHITE,
                        font=("Segoe UI", 11, "bold"),
                        borderwidth=1)
        style.map('Treeview',
                  background=[('selected', self.DARK_RED)],
                  foreground=[('selected', self.WHITE)])
        style.map('Treeview.Heading',
                  background=[('active', self.DARK_RED)])
        style.configure('TScrollbar', background=self.LIGHT_GRAY)

    def setup_ui(self):
        self.root.configure(bg=self.LIGHT_GRAY)
        self.root.geometry("1400x850")
        self.root.minsize(1200, 700)

        main_container = tk.Frame(self.root, bg=self.LIGHT_GRAY)
        main_container.pack(fill=tk.BOTH, expand=True)
        self.setup_header(main_container)

        content_frame = tk.Frame(main_container, bg=self.LIGHT_GRAY)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        notebook = ttk.Notebook(content_frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Tab 1: Book Management
        self.book_tab = tk.Frame(notebook, bg=self.WHITE)
        notebook.add(self.book_tab, text="📚 Book Management")
        self.setup_book_management_tab()

        # Tab 2: Book Status
        self.status_tab = tk.Frame(notebook, bg=self.WHITE)
        notebook.add(self.status_tab, text="📊 Book Status")
        self.setup_book_status_tab()

        # Tab 3: Transactions
        self.transaction_tab = tk.Frame(notebook, bg=self.WHITE)
        notebook.add(self.transaction_tab, text="📋 Transactions")
        self.setup_transactions_tab()

        # Tab 4: Book Requests
        self.requests_tab = tk.Frame(notebook, bg=self.WHITE)
        notebook.add(self.requests_tab, text="📤 Book Requests")
        self.setup_book_requests_tab()

    def setup_header(self, parent):
        header = tk.Frame(parent, bg=self.PRIMARY_RED, height=90)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        left_frame = tk.Frame(header, bg=self.PRIMARY_RED)
        left_frame.pack(side=tk.LEFT, padx=30, pady=20, fill=tk.Y)

        title_label = tk.Label(
            left_frame,
            text="📚 LIBRARY MANAGEMENT",
            font=("Segoe UI", 22, "bold"),
            fg=self.WHITE,
            bg=self.PRIMARY_RED
        )
        title_label.pack(side=tk.TOP, anchor=tk.W)

        user_label = tk.Label(
            left_frame,
            text=f"Admin: {self.user_data['username']}",
            font=("Segoe UI", 11),
            fg="#F0F0F0",
            bg=self.PRIMARY_RED
        )
        user_label.pack(side=tk.TOP, anchor=tk.W, pady=(5, 0))

        # Logout button
        right_frame = tk.Frame(header, bg=self.PRIMARY_RED)
        right_frame.pack(side=tk.RIGHT, padx=30, pady=20)

        logout_btn = self.create_button(
            right_frame,
            text="🚪 LOGOUT",
            command=self.logout,
            bg=self.WHITE,
            fg=self.PRIMARY_RED,
            width=15
        )
        logout_btn.pack(side=tk.RIGHT, padx=5)

    def create_button(self, parent, text, command, bg=None, fg=None, width=15):
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg=bg or self.PRIMARY_RED,
            fg=fg or self.WHITE,
            command=command,
            relief=tk.FLAT,
            cursor="hand2",
            padx=15,
            pady=8,
            width=width,
            activebackground=self.DARK_RED if bg == self.PRIMARY_RED or bg is None else self.DARK_GRAY,
            activeforeground=self.WHITE,
            bd=0,
            highlightthickness=0
        )
        return btn

    def setup_book_management_tab(self):
        toolbar = tk.Frame(self.book_tab, bg=self.LIGHT_GRAY, height=70)
        toolbar.pack(fill=tk.X, padx=15, pady=15)
        toolbar.pack_propagate(False)

        tk.Label(
            toolbar,
            text="📚 Book Management",
            font=("Segoe UI", 14, "bold"),
            fg=self.PRIMARY_RED,
            bg=self.LIGHT_GRAY
        ).pack(anchor=tk.W, pady=(0, 10))
        button_frame = tk.Frame(toolbar, bg=self.LIGHT_GRAY)
        button_frame.pack(fill=tk.X, pady=(0, 0))

        buttons = [
            ("➕ ADD BOOK", self.add_book, self.SUCCESS_GREEN),
            ("✏️ UPDATE", self.update_book, self.WARNING_ORANGE),
            ("🗑️ DELETE", self.delete_book, self.PRIMARY_RED),
            ("🔄 REFRESH", self.load_books, self.INFO_BLUE),
        ]

        for text, command, color in buttons:
            btn = self.create_button(
                button_frame,
                text=text,
                command=command,
                bg=color,
                fg=self.WHITE,
                width=16
            )
            btn.pack(side=tk.LEFT, padx=5)

        # Frame
        separator = ttk.Separator(self.book_tab, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, padx=15)
        table_frame = tk.Frame(self.book_tab, bg=self.WHITE)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Scrollbars
        columns = ("ID", "Title", "Author", "ISBN", "Total Qty", "Available Qty")
        self.books_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            height=18,
            show="headings"
        )

        # Column
        for col in columns:
            self.books_tree.heading(col, text=col)
            if col == "ID":
                self.books_tree.column(col, width=40, anchor="center")
            elif col in ("Total Qty", "Available Qty"):
                self.books_tree.column(col, width=100, anchor="center")
            else:
                self.books_tree.column(col, width=150, anchor="w")

        # Scrollbar
        self.books_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient=tk.VERTICAL,
            command=self.books_tree.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.books_tree.configure(yscroll=scrollbar.set)

        self.books_tree.tag_configure('oddrow', background=self.LIGHT_GRAY)
        self.books_tree.tag_configure('evenrow', background=self.WHITE)
        self.load_books()

    def setup_book_status_tab(self):
        main_frame = tk.Frame(self.status_tab, bg=self.WHITE)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # title and refresh button
        header_frame = tk.Frame(main_frame, bg=self.WHITE)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Title
        tk.Label(
            header_frame,
            text="📊 Library Statistics Dashboard",
            font=("Segoe UI", 14, "bold"),
            fg=self.PRIMARY_RED,
            bg=self.WHITE
        ).pack(anchor=tk.W, side=tk.LEFT)

        # Refresh
        refresh_header_btn = self.create_button(
            header_frame,
            text="🔄 REFRESH ALL",
            command=self.load_book_status,
            bg=self.INFO_BLUE,
            fg=self.WHITE,
            width=20
        )
        refresh_header_btn.pack(anchor=tk.E, side=tk.RIGHT)

        # Statistics
        stats_container = tk.Frame(main_frame, bg=self.WHITE)
        stats_container.pack(fill=tk.X, pady=(0, 20))

        # Total books
        self.total_books_label = self.create_stat_card(
            stats_container,
            "Total Books",
            "0",
            self.PRIMARY_RED,
            self.WHITE)

        # Available books card
        self.available_books_label = self.create_stat_card(
            stats_container,
            "Available",
            "0",
            self.SUCCESS_GREEN,
            self.WHITE)

        # Borrowed books
        self.borrowed_books_label = self.create_stat_card(
            stats_container,
            "Borrowed",
            "0",
            self.INFO_BLUE,
            self.WHITE)

        # Separator
        separator = ttk.Separator(main_frame, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=20)
        status_header = tk.Frame(main_frame, bg=self.WHITE)
        status_header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            status_header,
            text="📖 Individual Book Status",
            font=("Segoe UI", 12, "bold"),
            fg=self.PRIMARY_RED,
            bg=self.WHITE
        ).pack(anchor=tk.W, side=tk.LEFT)
        refresh_status_btn = self.create_button(
            status_header,
            text="🔄 REFRESH STATUS",
            command=self.load_book_status,
            bg=self.PRIMARY_RED,
            fg=self.WHITE,
            width=20)
        refresh_status_btn.pack(anchor=tk.E, side=tk.RIGHT)

        # Table frame
        tree_frame = tk.Frame(main_frame, bg=self.WHITE)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("Title", "Author", "Total", "Available", "Borrowed")
        self.status_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            height=12,
            show="headings")

        for col in columns:
            self.status_tree.heading(col, text=col)
            if col in ("Total", "Available", "Borrowed"):
                self.status_tree.column(col, width=100, anchor="center")
            else:
                self.status_tree.column(col, width=160, anchor="w")

        self.status_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient=tk.VERTICAL,
            command=self.status_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_tree.configure(yscroll=scrollbar.set)
        self.status_tree.tag_configure('oddrow', background=self.LIGHT_GRAY)
        self.status_tree.tag_configure('evenrow', background=self.WHITE)
        self.load_book_status()

    def create_stat_card(self, parent, title, value, bg_color, text_color):
        card = tk.Frame(parent, bg=bg_color, relief=tk.RAISED, bd=2)
        card.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True, ipady=20)
        title_label = tk.Label(
            card,
            text=title,
            font=("Segoe UI", 11, "bold"),
            fg=text_color,
            bg=bg_color)
        title_label.pack(anchor=tk.CENTER, pady=(0, 10))

        value_label = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 32, "bold"),
            fg=text_color,
            bg=bg_color)
        value_label.pack(anchor=tk.CENTER)
        return value_label

    def setup_transactions_tab(self):
        toolbar = tk.Frame(self.transaction_tab, bg=self.LIGHT_GRAY, height=70)
        toolbar.pack(fill=tk.X, padx=15, pady=15)
        toolbar.pack_propagate(False)

        # Title
        tk.Label(
            toolbar,
            text="📋 Transaction History",
            font=("Segoe UI", 14, "bold"),
            fg=self.PRIMARY_RED,
            bg=self.LIGHT_GRAY).pack(anchor=tk.W, pady=(0, 10))

        # Refresh button
        refresh_btn = self.create_button(
            toolbar,
            text="🔄 REFRESH TRANSACTIONS",
            command=self.load_transactions,
            bg=self.PRIMARY_RED,
            fg=self.WHITE,
            width=30)
        refresh_btn.pack(anchor=tk.W)

        separator = ttk.Separator(self.transaction_tab, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, padx=15)
        tree_frame = tk.Frame(self.transaction_tab, bg=self.WHITE)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        columns = ("ID", "User", "Book Title", "Quantity", "Date", "Due Date")
        self.transactions_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            height=18,
            show="headings")

        for col in columns:
            self.transactions_tree.heading(col, text=col)
            if col == "ID":
                self.transactions_tree.column(col, width=40, anchor="center")
            elif col in ("Quantity", "Date", "Due Date"):
                self.transactions_tree.column(col, width=100, anchor="center")
            else:
                self.transactions_tree.column(col, width=120, anchor="w")

        self.transactions_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient=tk.VERTICAL,
            command=self.transactions_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.transactions_tree.configure(yscroll=scrollbar.set)
        self.transactions_tree.tag_configure('oddrow', background=self.LIGHT_GRAY)
        self.transactions_tree.tag_configure('evenrow', background=self.WHITE)
        self.load_transactions()

    def setup_book_requests_tab(self):
        toolbar = tk.Frame(self.requests_tab, bg=self.LIGHT_GRAY, height=70)
        toolbar.pack(fill=tk.X, padx=15, pady=15)
        toolbar.pack_propagate(False)

        # Title
        tk.Label(
            toolbar,
            text="📤 Book Requests",
            font=("Segoe UI", 14, "bold"),
            fg=self.PRIMARY_RED,
            bg=self.LIGHT_GRAY).pack(anchor=tk.W, pady=(0, 10))

        # Button frame
        button_frame = tk.Frame(toolbar, bg=self.LIGHT_GRAY)
        button_frame.pack(fill=tk.X, pady=(0, 0))

        # Refresh button
        refresh_btn = self.create_button(
            button_frame,
            text="🔄 REFRESH REQUESTS",
            command=self.load_book_requests,
            bg=self.INFO_BLUE,
            fg=self.WHITE,
            width=20)
        refresh_btn.pack(side=tk.LEFT, padx=5)

        # Approve button
        approve_btn = self.create_button(
            button_frame,
            text="✅ APPROVE SELECTED",
            command=self.approve_request,
            bg=self.SUCCESS_GREEN,
            fg=self.WHITE,
            width=20)
        approve_btn.pack(side=tk.LEFT, padx=5)

        # Reject button
        reject_btn = self.create_button(
            button_frame,
            text="❌ REJECT SELECTED",
            command=self.reject_request,
            bg=self.PRIMARY_RED,
            fg=self.WHITE,
            width=20)
        reject_btn.pack(side=tk.LEFT, padx=5)

        separator = ttk.Separator(self.requests_tab, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, padx=15)
        tree_frame = tk.Frame(self.requests_tab, bg=self.WHITE)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Columns
        columns = ("ID", "Student", "Book Title", "Quantity", "Status", "Request Date")
        self.requests_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            height=18,
            show="headings")

        for col in columns:
            self.requests_tree.heading(col, text=col)
            if col == "ID":
                self.requests_tree.column(col, width=40, anchor="center")
            elif col in ("Quantity", "Request Date"):
                self.requests_tree.column(col, width=100, anchor="center")
            elif col == "Status":
                self.requests_tree.column(col, width=90, anchor="center")
            else:
                self.requests_tree.column(col, width=140, anchor="w")

        self.requests_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient=tk.VERTICAL,
            command=self.requests_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.requests_tree.configure(yscroll=scrollbar.set)

        # Status Color
        self.requests_tree.tag_configure('oddrow', background=self.LIGHT_GRAY)
        self.requests_tree.tag_configure('evenrow', background=self.WHITE)
        self.requests_tree.tag_configure('pending', foreground=self.WARNING_ORANGE)
        self.requests_tree.tag_configure('approved', foreground=self.SUCCESS_GREEN)
        self.requests_tree.tag_configure('rejected', foreground=self.PRIMARY_RED)
        self.load_book_requests()

    def load_books(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)

        try:
            books = self.db_manager.get_all_books()
            if not books:
                return

            for idx, book in enumerate(books):
                tag = 'oddrow' if idx % 2 == 0 else 'evenrow'
                self.books_tree.insert('', tk.END, values=(
                    book.get('book_id', ''),
                    book.get('title', ''),
                    book.get('author', ''),
                    book.get('isbn', ''),
                    book.get('quantity', 0),
                    book.get('available_quantity', 0)), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error Loading Books", f"Failed to load books: {str(e)}")

    def load_book_status(self):
        try:
            books = self.db_manager.get_all_books()

            if not books:
                self.total_books_label.config(text="0")
                self.available_books_label.config(text="0")
                self.borrowed_books_label.config(text="0")
                for item in self.status_tree.get_children():
                    self.status_tree.delete(item)
                return

            total_qty = sum(int(book.get('quantity', 0)) for book in books)
            available_qty = sum(int(book.get('available_quantity', 0)) for book in books)
            borrowed_qty = total_qty - available_qty

            self.total_books_label.config(text=f"{total_qty}")
            self.available_books_label.config(text=f"{available_qty}")
            self.borrowed_books_label.config(text=f"{borrowed_qty}")

            for item in self.status_tree.get_children():
                self.status_tree.delete(item)

            for idx, book in enumerate(books):
                tag = 'oddrow' if idx % 2 == 0 else 'evenrow'
                total = int(book.get('quantity', 0))
                available = int(book.get('available_quantity', 0))
                borrowed = total - available

                self.status_tree.insert('', tk.END, values=(
                    book.get('title', ''),
                    book.get('author', ''),
                    total,
                    available,
                    borrowed), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error Loading Statistics", f"Failed to load statistics: {str(e)}")

    def load_transactions(self):
        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)

        try:
            transactions = self.db_manager.get_all_transactions()

            if not transactions:
                return

            for idx, trans in enumerate(transactions):
                tag = 'oddrow' if idx % 2 == 0 else 'evenrow'

                transaction_id = trans.get('transaction_id', '')
                username = trans.get('username', '')
                title = trans.get('title', '')

                try:
                    transaction_date = trans.get('transaction_date', 'N/A')
                    if transaction_date and transaction_date != 'N/A':
                        transaction_date = transaction_date[:10]
                    else:
                        transaction_date = 'N/A'
                except:
                    transaction_date = 'N/A'

                try:
                    due_date = trans.get('due_date', 'N/A')
                    if due_date and due_date != 'N/A':
                        due_date = due_date[:10]
                    else:
                        due_date = 'N/A'
                except:
                    due_date = 'N/A'

                quantity = trans.get('quantity', 1)
                if quantity is None:
                    quantity = 1

                self.transactions_tree.insert('', tk.END, values=(
                    transaction_id,
                    username,
                    title,
                    quantity,
                    transaction_date,
                    due_date), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error Loading Transactions", f"Failed to load transactions: {str(e)}")

    def load_book_requests(self):
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        try:
            requests = self.db_manager.get_all_book_requests()

            if not requests:
                return

            for idx, req in enumerate(requests):
                row_tag = 'oddrow' if idx % 2 == 0 else 'evenrow'
                status = req.get('status', 'PENDING').upper()

                if status == 'PENDING':
                    status_tag = 'pending'
                elif status == 'APPROVED':
                    status_tag = 'approved'
                else:
                    status_tag = 'rejected'

                request_id = req.get('request_id', '')
                username = req.get('username', '')
                title = req.get('title', '')
                quantity = req.get('quantity', 1)

                try:
                    request_date = req.get('request_date', 'N/A')
                    if request_date and request_date != 'N/A':
                        request_date = request_date[:10]
                    else:
                        request_date = 'N/A'
                except:
                    request_date = 'N/A'

                self.requests_tree.insert('', tk.END, values=(
                    request_id,
                    username,
                    title,
                    quantity,
                    status,
                    request_date), tags=(row_tag, status_tag))
        except Exception as e:
            messagebox.showerror("Error Loading Requests", f"Failed to load requests: {str(e)}")

    def approve_request(self):
        selection = self.requests_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a request to approve")
            return

        item = selection[0]
        values = self.requests_tree.item(item, 'values')

        if not values or len(values) < 5:
            messagebox.showwarning("Warning", "Invalid request selection")
            return

        request_id, username, title, quantity, status = values[0], values[1], values[2], values[3], values[4]

        if status != "PENDING":
            messagebox.showwarning("Warning", f"This request is already {status.lower()}")
            return

        try:
            self.db_manager.approve_request(int(request_id))
            messagebox.showinfo("Success", f"✅ Request approved!\n\n'{title}' ({quantity}) will be borrowed by {username}")
            self.load_book_requests()
            self.load_transactions()
            self.load_book_status()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to approve request: {str(e)}")

    def reject_request(self):
        selection = self.requests_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a request to reject")
            return

        item = selection[0]
        values = self.requests_tree.item(item, 'values')

        if not values or len(values) < 5:
            messagebox.showwarning("Warning", "Invalid request selection")
            return

        request_id, username, title, quantity, status = values[0], values[1], values[2], values[3], values[4]

        if status != "PENDING":
            messagebox.showwarning("Warning", f"This request is already {status.lower()}")
            return

        if messagebox.askyesno("Confirm Rejection", f"Are you sure you want to reject this request?\n\nStudent: {username}\nBook: {title}\nQuantity: {quantity}"):
            try:
                self.db_manager.reject_request(int(request_id))
                messagebox.showinfo("Success", f"✅ Request rejected!\n\nNotified {username}")
                self.load_book_requests()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to reject request: {str(e)}")

    def add_book(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add New Book")
        add_window.geometry("500x500")
        add_window.configure(bg=self.WHITE)
        add_window.resizable(False, False)
        add_window.grab_set()

        header = tk.Frame(add_window, bg=self.PRIMARY_RED, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="➕ Add New Book",
            font=("Segoe UI", 14, "bold"),
            fg=self.WHITE,
            bg=self.PRIMARY_RED
        ).pack(pady=15)

        content = tk.Frame(add_window, bg=self.WHITE)
        content.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        fields = [
            ("Book Title", "title"),
            ("Author Name", "author"),
            ("ISBN", "isbn"),
            ("Quantity", "quantity")]
        entries = {}

        for label_text, key in fields:
            tk.Label(
                content,
                text=label_text,
                font=("Segoe UI", 11, "bold"),
                fg=self.PRIMARY_RED,
                bg=self.WHITE).pack(anchor=tk.W, pady=(15, 5))

            entry = tk.Entry(
                content,
                font=("Segoe UI", 11),
                width=45,
                relief=tk.FLAT,
                bd=1,
                highlightthickness=2,
                highlightcolor=self.PRIMARY_RED,
                highlightbackground=self.BORDER_GRAY)
            entry.pack(pady=(0, 10), fill=tk.X)
            entries[key] = entry

        def save_book():
            # Validation
            if not entries['title'].get().strip():
                messagebox.showerror("Validation Error", "Please enter book title", parent=add_window)
                return
            if not entries['author'].get().strip():
                messagebox.showerror("Validation Error", "Please enter author name", parent=add_window)
                return
            if not entries['isbn'].get().strip():
                messagebox.showerror("Validation Error", "Please enter ISBN", parent=add_window)
                return
            if not entries['quantity'].get().strip():
                messagebox.showerror("Validation Error", "Please enter quantity", parent=add_window)
                return

            try:
                quantity = int(entries['quantity'].get())
                if quantity <= 0:
                    messagebox.showerror("Validation Error", "Quantity must be greater than 0", parent=add_window)
                    return

                self.db_manager.add_book(
                    entries['title'].get().strip(),
                    entries['author'].get().strip(),
                    entries['isbn'].get().strip(),
                    quantity
                )
                messagebox.showinfo("Success", "✅ Book added successfully!", parent=add_window)
                self.load_books()
                self.load_book_status()
                add_window.destroy()
            except ValueError:
                messagebox.showerror("Validation Error", "Quantity must be a valid number", parent=add_window)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add book: {str(e)}", parent=add_window)

        # Buttons frame
        button_frame = tk.Frame(content, bg=self.WHITE)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        save_btn = self.create_button(
            button_frame,
            text="✅ SAVE BOOK",
            command=save_book,
            bg=self.SUCCESS_GREEN,
            fg=self.WHITE,
            width=20
        )
        save_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = self.create_button(
            button_frame,
            text="❌ CANCEL",
            command=add_window.destroy,
            bg=self.BORDER_GRAY,
            fg=self.DARK_GRAY,
            width=20
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)

    def delete_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a book to delete")
            return

        item = selection[0]
        values = self.books_tree.item(item, 'values')

        if not values or len(values) < 2:
            messagebox.showwarning("Warning", "Invalid book selection")
            return

        book_id = values[0]
        book_title = values[1]

        if messagebox.askyesno(
                "Confirm Delete",
                f"Are you sure you want to delete:\n\n'{book_title}'?\n\nThis action cannot be undone."
        ):
            try:
                self.db_manager.delete_book(int(book_id))
                messagebox.showinfo("Success", "✅ Book deleted successfully!")
                self.load_books()
                self.load_book_status()
            except ValueError:
                messagebox.showerror("Error", "Invalid book ID")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete book: {str(e)}")

    def update_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a book to update")
            return

        item = selection[0]
        values = self.books_tree.item(item, 'values')

        if not values or len(values) < 6:
            messagebox.showwarning("Warning", "Invalid book selection")
            return

        book_id, title, author, isbn, total_qty, available_qty = values

        update_window = tk.Toplevel(self.root)
        update_window.title("Update Book")
        update_window.geometry("500x500")
        update_window.configure(bg=self.WHITE)
        update_window.resizable(False, False)
        update_window.grab_set()

        header = tk.Frame(update_window, bg=self.PRIMARY_RED, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="✏️ Update Book",
            font=("Segoe UI", 14, "bold"),
            fg=self.WHITE,
            bg=self.PRIMARY_RED
        ).pack(pady=15)

        content = tk.Frame(update_window, bg=self.WHITE)
        content.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        fields = [
            ("Book Title", title),
            ("Author Name", author),
            ("ISBN", isbn),
            ("Quantity", total_qty)]
        entries = {}
        field_keys = ["title", "author", "isbn", "quantity"]

        for (label_text, initial_value), key in zip(fields, field_keys):
            tk.Label(
                content,
                text=label_text,
                font=("Segoe UI", 11, "bold"),
                fg=self.PRIMARY_RED,
                bg=self.WHITE
            ).pack(anchor=tk.W, pady=(15, 5))

            entry = tk.Entry(
                content,
                font=("Segoe UI", 11),
                width=45,
                relief=tk.FLAT,
                bd=1,
                highlightthickness=2,
                highlightcolor=self.PRIMARY_RED,
                highlightbackground=self.BORDER_GRAY)
            entry.insert(0, str(initial_value))
            entry.pack(pady=(0, 10), fill=tk.X)
            entries[key] = entry

        def save_update():
            if not entries['title'].get().strip():
                messagebox.showerror("Validation Error", "Please enter book title", parent=update_window)
                return
            if not entries['author'].get().strip():
                messagebox.showerror("Validation Error", "Please enter author name", parent=update_window)
                return
            if not entries['isbn'].get().strip():
                messagebox.showerror("Validation Error", "Please enter ISBN", parent=update_window)
                return
            if not entries['quantity'].get().strip():
                messagebox.showerror("Validation Error", "Please enter quantity", parent=update_window)
                return

            try:
                quantity = int(entries['quantity'].get())
                if quantity <= 0:
                    messagebox.showerror("Validation Error", "Quantity must be greater than 0", parent=update_window)
                    return

                self.db_manager.update_book(
                    int(book_id),
                    entries['title'].get().strip(),
                    entries['author'].get().strip(),
                    entries['isbn'].get().strip(),
                    quantity)
                messagebox.showinfo("Success", "✅ Book updated successfully!", parent=update_window)
                self.load_books()
                self.load_book_status()
                update_window.destroy()
            except ValueError:
                messagebox.showerror("Validation Error", "Quantity must be a valid number", parent=update_window)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update book: {str(e)}", parent=update_window)

        # Buttons
        button_frame = tk.Frame(content, bg=self.WHITE)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        update_btn = self.create_button(
            button_frame,
            text="✅ UPDATE BOOK",
            command=save_update,
            bg=self.WARNING_ORANGE,
            fg=self.WHITE,
            width=20)
        update_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = self.create_button(
            button_frame,
            text="❌ CANCEL",
            command=update_window.destroy,
            bg=self.BORDER_GRAY,
            fg=self.DARK_GRAY,
            width=20)
        cancel_btn.pack(side=tk.LEFT, padx=5)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.logout_callback()