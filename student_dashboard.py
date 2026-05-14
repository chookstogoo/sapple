import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from barcode_generator import BarcodeGenerator
from PIL import Image, ImageTk
import io
from datetime import datetime
import webbrowser
import threading

class StudentDashboard:
    def __init__(self, root, user_data, db_manager, logout_callback):
        self.root = root
        self.user_data = user_data
        self.db_manager = db_manager
        self.logout_callback = logout_callback
        self.PRIMARY_COLOR = "#DC143C"
        self.SECONDARY_COLOR = "#FFFFFF"
        self.DARK_BG = "#F8F9FA"
        self.TEXT_COLOR = "#2C3E50"
        self.ACCENT_COLOR = "#E74C3C"
        self.SUCCESS_COLOR = "#27AE60"
        self.INFO_COLOR = "#3498DB"
        self.BORDER_COLOR = "#ECF0F1"
        self.LIGHT_GRAY = "#F5F6FA"
        self.SHADOW_COLOR = "#BDC3C7"
        self.barcode_generator = BarcodeGenerator()
        self.root.configure(bg=self.DARK_BG)
        self.root.geometry("900x600")
        self.root.minsize(900, 600)
        self.setup_ui()

    def setup_ui(self):
        main_container = tk.Frame(self.root, bg=self.DARK_BG)
        main_container.pack(fill=tk.BOTH, expand=True)

        self._create_header(main_container)

        content_container = tk.Frame(main_container, bg=self.DARK_BG)
        content_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        right_panel = tk.Frame(content_container, bg=self.SECONDARY_COLOR, relief=tk.FLAT, bd=0)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self._create_main_content(right_panel)

    def _create_header(self, parent):
        header = tk.Frame(parent, bg=self.PRIMARY_COLOR, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        # Header content
        header_content = tk.Frame(header, bg=self.PRIMARY_COLOR)
        header_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        # Left side - Welcome message with icon
        left_header = tk.Frame(header_content, bg=self.PRIMARY_COLOR)
        left_header.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        welcome_text = tk.Label(
            left_header,
            text="📚 Library Management",
            font=("Segoe UI", 14, "bold"),
            fg=self.SECONDARY_COLOR,
            bg=self.PRIMARY_COLOR)
        welcome_text.pack(anchor=tk.W, pady=(2, 0))

        user_info = tk.Label(
            left_header,
            text=f"Welcome, {self.user_data['username']}! 👤 | Student",
            font=("Segoe UI", 9),
            fg="#FFD700",
            bg=self.PRIMARY_COLOR)
        user_info.pack(anchor=tk.W, pady=(0, 2))

        # Logout
        right_header = tk.Frame(header_content, bg=self.PRIMARY_COLOR)
        right_header.pack(side=tk.RIGHT)

        logout_btn = tk.Button(
            right_header,
            text="🚪 LOGOUT",
            font=("Segoe UI", 9, "bold"),
            bg=self.SECONDARY_COLOR,
            fg=self.PRIMARY_COLOR,
            command=self.logout,
            relief=tk.FLAT,
            cursor="hand2",
            padx=15,
            pady=6,
            activebackground="#FFE4E1",
            activeforeground=self.PRIMARY_COLOR)
        logout_btn.pack()

    def _create_main_content(self, parent):
        self._create_search_section(parent)
        self._create_books_section(parent)
        self._create_action_buttons(parent)
        self.load_books()

    def _create_search_section(self, parent):
        search_container = tk.Frame(parent, bg=self.LIGHT_GRAY, relief=tk.FLAT, bd=0)
        search_container.pack(fill=tk.X, pady=(0, 12))
        search_frame = tk.Frame(search_container, bg=self.LIGHT_GRAY)
        search_frame.pack(fill=tk.X, padx=0, pady=8)

        search_icon = tk.Label(
            search_frame,
            text="🔍",
            font=("Segoe UI", 12),
            fg=self.PRIMARY_COLOR,
            bg=self.LIGHT_GRAY)
        search_icon.pack(side=tk.LEFT, padx=(10, 8))

        search_label = tk.Label(
            search_frame,
            text="Search Books:",
            font=("Segoe UI", 9, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.LIGHT_GRAY)
        search_label.pack(side=tk.LEFT, padx=(0, 8))

        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_books())

        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 9),
            width=40,
            relief=tk.FLAT,
            bd=0,
            bg=self.SECONDARY_COLOR,
            fg=self.TEXT_COLOR,
            insertbackground=self.PRIMARY_COLOR)
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        search_entry.bind("<Enter>", lambda e: search_entry.config(bg="#FFFFFF"))
        search_entry.bind("<Leave>", lambda e: search_entry.config(bg=self.SECONDARY_COLOR))

    def _create_books_section(self, parent):
        books_container = tk.Frame(parent, bg=self.SECONDARY_COLOR, relief=tk.FLAT, bd=0)
        books_container.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        title_frame = tk.Frame(books_container, bg=self.SECONDARY_COLOR)
        title_frame.pack(fill=tk.X, padx=0, pady=(8, 8))
        title = tk.Label(
            title_frame,
            text="📖 Available Books",
            font=("Segoe UI", 11, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.SECONDARY_COLOR)
        title.pack(anchor=tk.W, padx=10)
        separator = tk.Frame(books_container, bg=self.BORDER_COLOR, height=1)
        separator.pack(fill=tk.X, padx=10, pady=(0, 8))
        tree_frame = tk.Frame(books_container, bg=self.SECONDARY_COLOR)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "Treeview",
            background=self.SECONDARY_COLOR,
            foreground=self.TEXT_COLOR,
            rowheight=24,
            fieldbackground=self.SECONDARY_COLOR,
            font=("Segoe UI", 8))
        style.configure(
            "Treeview.Heading",
            background=self.LIGHT_GRAY,
            foreground=self.TEXT_COLOR,
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            borderwidth=0)
        style.map("Treeview", background=[("selected", self.INFO_COLOR)], foreground=[("selected", "white")])

        columns = ("ID", "Title", "Author", "ISBN", "Available", "Status")
        self.books_tree = ttk.Treeview(tree_frame, columns=columns, height=8, show="headings", style="Treeview")

        for col in columns:
            self.books_tree.heading(col, text=col)
            if col == "ID":
                self.books_tree.column(col, width=35, anchor="center")
            elif col == "Available":
                self.books_tree.column(col, width=70, anchor="center")
            elif col == "Status":
                self.books_tree.column(col, width=80, anchor="center")
            else:
                self.books_tree.column(col, width=100)

        self.books_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.books_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.books_tree.configure(yscroll=scrollbar.set)

        self.books_tree.bind('<Double-1>', self.on_book_selected)
        self.books_tree.bind('<Button-1>', self.on_tree_select)

    def on_tree_select(self, event):
        pass

    def _create_action_buttons(self, parent):
        button_frame = tk.Frame(parent, bg=self.DARK_BG)
        button_frame.pack(fill=tk.X, pady=(0, 0))

        buttons_container = tk.Frame(button_frame, bg=self.DARK_BG)
        buttons_container.pack(fill=tk.X, pady=10)
        borrow_btn = self._create_modern_button(
            buttons_container,
            "📤 REQUEST BOOK",
            self.request_book,
            self.PRIMARY_COLOR)
        borrow_btn.pack(side=tk.LEFT, padx=5)

        return_btn = self._create_modern_button(
            buttons_container,
            "📥 RETURN BOOK",
            self.return_book,
            self.SUCCESS_COLOR)
        return_btn.pack(side=tk.LEFT, padx=5)

        my_books_btn = self._create_modern_button(
            buttons_container,
            "📚 MY BORROWED BOOKS",
            self.show_borrowed_books,
            self.INFO_COLOR)
        my_books_btn.pack(side=tk.LEFT, padx=5)

        # My Requests button
        my_requests_btn = self._create_modern_button(
            buttons_container,
            "📋 MY REQUESTS",
            self.show_my_requests,
            "#F39C12"
        )
        my_requests_btn.pack(side=tk.LEFT, padx=5)

        # Refresh button
        refresh_btn = self._create_modern_button(
            buttons_container,
            "🔄 REFRESH",
            self.refresh_books,
            "#9B59B6")
        refresh_btn.pack(side=tk.LEFT, padx=5)

    def _create_modern_button(self, parent, text, command, bg_color):
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg=bg_color,
            fg=self.SECONDARY_COLOR,
            command=command,
            relief=tk.FLAT,
            cursor="hand2",
            padx=16,
            pady=10,
            activebackground=bg_color,
            activeforeground=self.SECONDARY_COLOR,
            bd=0)
        return btn

    def load_books(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)

        try:
            books = self.db_manager.get_all_books()

            for idx, book in enumerate(books):
                status = "Available" if book['available_quantity'] > 0 else "Not Available"
                tag = "available" if book['available_quantity'] > 0 else "unavailable"

                title = book['title'][:30] if len(book['title']) > 30 else book['title']
                author = book['author'][:15] if len(book['author']) > 15 else book['author']

                self.books_tree.insert('', tk.END, values=(
                    book['book_id'],
                    title,
                    author,
                    book['isbn'],
                    book['available_quantity'],
                    status), tags=(tag,))

            self.books_tree.tag_configure("available", foreground=self.SUCCESS_COLOR)
            self.books_tree.tag_configure("unavailable", foreground=self.ACCENT_COLOR)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load books: {str(e)}")

    def search_books(self):
        search_term = self.search_var.get()

        for item in self.books_tree.get_children():
            self.books_tree.delete(item)

        if not search_term:
            self.load_books()
            return

        try:
            books = self.db_manager.search_books(search_term)

            for book in books:
                status = "Available" if book['available_quantity'] > 0 else "Not Available"
                tag = "available" if book['available_quantity'] > 0 else "unavailable"

                title = book['title'][:30] if len(book['title']) > 30 else book['title']
                author = book['author'][:15] if len(book['author']) > 15 else book['author']

                self.books_tree.insert('', tk.END, values=(
                    book['book_id'],
                    title,
                    author,
                    book['isbn'],
                    book['available_quantity'],
                    status), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search books: {str(e)}")

    def refresh_books(self):
        self.search_var.set("")
        self.load_books()
        messagebox.showinfo("✅ Success", "Books list refreshed successfully!")

    def on_book_selected(self, event):
        selection = self.books_tree.selection()
        if not selection:
            return

        item = selection[0]
        values = self.books_tree.item(item, 'values')
        book_id, title, author, isbn, available, status = values

        self.show_barcode(int(book_id), title, author, isbn)

    def show_barcode(self, book_id, title, author, isbn):
        barcode_window = tk.Toplevel(self.root)
        barcode_window.title("📖 Book Info & Barcode")
        barcode_window.geometry("500x500")
        barcode_window.configure(bg=self.DARK_BG)
        barcode_window.resizable(False, False)

        # Header
        header = tk.Frame(barcode_window, bg=self.PRIMARY_COLOR, height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_label = tk.Label(
            header,
            text="📖 Book Details & Barcode",
            font=("Segoe UI", 12, "bold"),
            fg=self.SECONDARY_COLOR,
            bg=self.PRIMARY_COLOR)
        header_label.pack(pady=10)

        # Content
        content = tk.Frame(barcode_window, bg=self.DARK_BG)
        content.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Info card
        info_frame = tk.Frame(content, bg=self.SECONDARY_COLOR, relief=tk.FLAT, bd=0)
        info_frame.pack(fill=tk.X, pady=(0, 12))

        info_items = [
            ("📚", f"Title: {title[:35]}"),
            ("✍️", f"Author: {author[:25]}"),
            ("🔢", f"ISBN: {isbn}"),
            ("🆔", f"Book ID: {str(book_id)}")]

        for icon, value_text in info_items:
            item_frame = tk.Frame(info_frame, bg=self.SECONDARY_COLOR)
            item_frame.pack(fill=tk.X, padx=10, pady=4)

            icon_label = tk.Label(
                item_frame,
                text=icon,
                font=("Segoe UI", 10),
                fg=self.PRIMARY_COLOR,
                bg=self.SECONDARY_COLOR)
            icon_label.pack(side=tk.LEFT, padx=(0, 8))

            value = tk.Label(
                item_frame,
                text=value_text,
                font=("Segoe UI", 9),
                fg=self.TEXT_COLOR,
                bg=self.SECONDARY_COLOR,
                wraplength=300,
                justify=tk.LEFT)
            value.pack(side=tk.LEFT)

        barcode_section = tk.Frame(content, bg=self.SECONDARY_COLOR, relief=tk.FLAT, bd=0)
        barcode_section.pack(fill=tk.BOTH, expand=True, pady=8)

        barcode_label = tk.Label(
            barcode_section,
            text="ISBN Barcode",
            font=("Segoe UI", 10, "bold"),
            fg=self.PRIMARY_COLOR,
            bg=self.SECONDARY_COLOR)
        barcode_label.pack(pady=(8, 4))

        barcode_container = tk.Frame(barcode_section, bg=self.SECONDARY_COLOR)
        barcode_container.pack(pady=8, fill=tk.X)

        barcode_image_label = tk.Label(barcode_container, bg=self.SECONDARY_COLOR)
        barcode_image_label.pack(side=tk.LEFT, padx=(20, 10))

        scanner_btn_frame = tk.Frame(barcode_container, bg=self.SECONDARY_COLOR)
        scanner_btn_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)

        scanner_btn = tk.Button(
            scanner_btn_frame,
            text="📱\nScan &\nSearch",
            font=("Segoe UI", 9, "bold"),
            bg=self.INFO_COLOR,
            fg=self.SECONDARY_COLOR,
            command=lambda: self.scan_and_search(isbn, title),
            relief=tk.FLAT,
            cursor="hand2",
            padx=10,
            pady=15,
            activebackground="#2980B9",
            activeforeground=self.SECONDARY_COLOR,
            bd=0,
            wraplength=50,
            justify=tk.CENTER
        )
        scanner_btn.pack(fill=tk.BOTH, expand=True)

        # Tooltip
        tooltip_label = tk.Label(
            scanner_btn_frame,
            text="Scan barcode\nto search on\nGoogle",
            font=("Segoe UI", 7),
            fg=self.TEXT_COLOR,
            bg=self.SECONDARY_COLOR
        )
        tooltip_label.pack(pady=(5, 0))

        try:
            barcode_img = self.barcode_generator.generate_barcode(isbn)
            barcode_photo = ImageTk.PhotoImage(barcode_img)
            barcode_image_label.config(image=barcode_photo)
            barcode_image_label.image = barcode_photo
        except Exception as e:
            error_label = tk.Label(
                barcode_section,
                text=f"Error generating barcode: {str(e)}",
                font=("Segoe UI", 9),
                fg=self.ACCENT_COLOR,
                bg=self.SECONDARY_COLOR
            )
            error_label.pack(pady=8)
            messagebox.showerror("Error", f"Failed to generate barcode: {str(e)}")

    def scan_and_search(self, isbn, title):
        try:
            # Create search URL with ISBN and book title
            search_query = f"{isbn} {title}"
            google_search_url = f"https://www.google.com/search?q={search_query}"
            webbrowser.open(google_search_url)
            messagebox.showinfo("📱 Scanner", f"🔍 Searching Google for:\n'{title}'\n\nISBN: {isbn}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open search: {str(e)}")

    def request_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️ Warning", "Please select a book to request")
            return

        item = selection[0]
        values = self.books_tree.item(item, 'values')
        book_id, title, author, isbn, available, status = values

        if status == "Not Available":
            messagebox.showerror("❌ Error", "This book is not available")
            return

        # Create request dialog
        request_window = tk.Toplevel(self.root)
        request_window.title("📤 Request Book")
        request_window.geometry("450x350")
        request_window.configure(bg=self.SECONDARY_COLOR)
        request_window.resizable(False, False)
        request_window.grab_set()

        # Header
        header = tk.Frame(request_window, bg=self.PRIMARY_COLOR, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_label = tk.Label(
            header,
            text="📤 Request Book",
            font=("Segoe UI", 14, "bold"),
            fg=self.SECONDARY_COLOR,
            bg=self.PRIMARY_COLOR
        )
        header_label.pack(pady=15)

        # Content frame
        content = tk.Frame(request_window, bg=self.SECONDARY_COLOR)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Book title display
        title_label = tk.Label(
            content,
            text=f"Book: {title}",
            font=("Segoe UI", 11, "bold"),
            fg=self.PRIMARY_COLOR,
            bg=self.SECONDARY_COLOR)
        title_label.pack(anchor=tk.W, pady=(0, 5))

        available_label = tk.Label(
            content,
            text=f"Available: {available} copies",
            font=("Segoe UI", 10),
            fg=self.TEXT_COLOR,
            bg=self.SECONDARY_COLOR)
        available_label.pack(anchor=tk.W, pady=(0, 15))

        qty_frame = tk.Frame(content, bg=self.SECONDARY_COLOR)
        qty_frame.pack(fill=tk.X, pady=15)

        qty_label = tk.Label(
            qty_frame,
            text="Request Quantity:",
            font=("Segoe UI", 11, "bold"),
            fg=self.PRIMARY_COLOR,
            bg=self.SECONDARY_COLOR)
        qty_label.pack(anchor=tk.W, pady=(0, 8))

        quantity_var = tk.IntVar(value=1)
        qty_spinbox = tk.Spinbox(
            qty_frame,
            from_=1,
            to=int(available),
            textvariable=quantity_var,
            font=("Segoe UI", 12),
            width=10,
            relief=tk.FLAT,
            bd=2,
            bg=self.LIGHT_GRAY,
            fg=self.TEXT_COLOR,
            highlightcolor=self.PRIMARY_COLOR,
            highlightbackground=self.BORDER_COLOR,
            highlightthickness=1
        )
        qty_spinbox.pack(anchor=tk.W, pady=(0, 20))

        # Button frame
        button_frame = tk.Frame(content, bg=self.SECONDARY_COLOR)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        def submit_request():
            try:
                quantity = quantity_var.get()
                if quantity <= 0:
                    messagebox.showerror("Validation Error", "Quantity must be greater than 0", parent=request_window)
                    return

                self.db_manager.request_book(
                    self.user_data['user_id'],
                    int(book_id),
                    quantity
                )
                messagebox.showinfo("✅ Success",
                                    f"Successfully requested {quantity} copy(ies) of '{title}'!\n\nWaiting for admin approval.",
                                    parent=request_window)
                self.load_books()
                request_window.destroy()
            except Exception as e:
                messagebox.showerror("❌ Error", f"Failed to request book: {str(e)}", parent=request_window)

        submit_btn = tk.Button(
            button_frame,
            text="✅ SUBMIT REQUEST",
            font=("Segoe UI", 11, "bold"),
            bg=self.SUCCESS_COLOR,
            fg=self.SECONDARY_COLOR,
            command=submit_request,
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10,
            activebackground="#229954",
            activeforeground=self.SECONDARY_COLOR,
            bd=0)
        submit_btn.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)

        cancel_btn = tk.Button(
            button_frame,
            text="❌ CANCEL",
            font=("Segoe UI", 11, "bold"),
            bg=self.BORDER_COLOR,
            fg=self.TEXT_COLOR,
            command=request_window.destroy,
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10,
            activebackground="#BDC3C7",
            activeforeground=self.TEXT_COLOR,
            bd=0)
        cancel_btn.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)

    def return_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️ Warning", "Please select a book to return")
            return

        item = selection[0]
        values = self.books_tree.item(item, 'values')
        book_id, title, author, isbn, available, status = values

        try:
            self.db_manager.return_book(self.user_data['user_id'], int(book_id))
            messagebox.showinfo("✅ Success", f"Successfully returned '{title}'!")
            self.load_books()
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def show_borrowed_books(self):
        try:
            borrowed_books = self.db_manager.get_user_borrowed_books(self.user_data['user_id'])

            if not borrowed_books:
                messagebox.showinfo("ℹ️ Info", "You have no borrowed books")
                return

            books_window = tk.Toplevel(self.root)
            books_window.title("My Borrowed Books")
            books_window.geometry("700x350")
            books_window.configure(bg=self.DARK_BG)

            # Header
            header = tk.Frame(books_window, bg=self.PRIMARY_COLOR, height=60)
            header.pack(fill=tk.X)
            header.pack_propagate(False)

            header_content = tk.Frame(header, bg=self.PRIMARY_COLOR)
            header_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

            title_label = tk.Label(
                header_content,
                text="📚 Your Borrowed Books",
                font=("Segoe UI", 12, "bold"),
                fg=self.SECONDARY_COLOR,
                bg=self.PRIMARY_COLOR)
            title_label.pack(anchor=tk.W)

            count_label = tk.Label(
                header_content,
                text=f"Total: {len(borrowed_books)} book(s)",
                font=("Segoe UI", 9),
                fg="#FFD700",
                bg=self.PRIMARY_COLOR)
            count_label.pack(anchor=tk.W, pady=(3, 0))

            # Content
            content = tk.Frame(books_window, bg=self.DARK_BG)
            content.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

            # Configure treeview style
            style = ttk.Style()
            style.configure(
                "Borrowed.Treeview",
                background=self.SECONDARY_COLOR,
                foreground=self.TEXT_COLOR,
                rowheight=26,
                fieldbackground=self.SECONDARY_COLOR,
                font=("Segoe UI", 8))
            style.configure(
                "Borrowed.Treeview.Heading",
                background=self.LIGHT_GRAY,
                foreground=self.TEXT_COLOR,
                font=("Segoe UI", 9, "bold"))
            style.map("Borrowed.Treeview", background=[("selected", self.INFO_COLOR)],
                      foreground=[("selected", "white")])

            # Treeview
            columns = ("Title", "Author", "ISBN", "Borrowed", "Due")
            tree = ttk.Treeview(content, columns=columns, height=11, show="headings", style="Borrowed.Treeview")

            for col in columns:
                tree.heading(col, text=col)
                if col in ("Borrowed", "Due"):
                    tree.column(col, width=100)
                else:
                    tree.column(col, width=130)

            for book in borrowed_books:
                title = book['title'][:20] if len(book['title']) > 20 else book['title']
                author = book['author'][:12] if len(book['author']) > 12 else book['author']

                tree.insert('', tk.END, values=(
                    title,
                    author,
                    book['isbn'],
                    book['transaction_date'][:10],
                    book['due_date'][:10]))

            tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

            scrollbar = ttk.Scrollbar(content, orient=tk.VERTICAL, command=tree.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            tree.configure(yscroll=scrollbar.set)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load borrowed books: {str(e)}")

    def show_my_requests(self):
        try:
            requests = self.db_manager.get_user_requests(self.user_data['user_id'])

            if not requests:
                messagebox.showinfo("ℹ️ Info", "You have no book requests")
                return

            requests_window = tk.Toplevel(self.root)
            requests_window.title("My Book Requests")
            requests_window.geometry("800x400")
            requests_window.configure(bg=self.DARK_BG)

            header = tk.Frame(requests_window, bg=self.PRIMARY_COLOR, height=60)
            header.pack(fill=tk.X)
            header.pack_propagate(False)

            header_content = tk.Frame(header, bg=self.PRIMARY_COLOR)
            header_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

            title_label = tk.Label(
                header_content,
                text="📋 Your Book Requests",
                font=("Segoe UI", 12, "bold"),
                fg=self.SECONDARY_COLOR,
                bg=self.PRIMARY_COLOR)
            title_label.pack(anchor=tk.W)

            count_label = tk.Label(
                header_content,
                text=f"Total: {len(requests)} request(s)",
                font=("Segoe UI", 9),
                fg="#FFD700",
                bg=self.PRIMARY_COLOR)
            count_label.pack(anchor=tk.W, pady=(3, 0))

            content = tk.Frame(requests_window, bg=self.DARK_BG)
            content.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

            style = ttk.Style()
            style.configure(
                "Requests.Treeview",
                background=self.SECONDARY_COLOR,
                foreground=self.TEXT_COLOR,
                rowheight=26,
                fieldbackground=self.SECONDARY_COLOR,
                font=("Segoe UI", 8))
            style.configure(
                "Requests.Treeview.Heading",
                background=self.LIGHT_GRAY,
                foreground=self.TEXT_COLOR,
                font=("Segoe UI", 9, "bold"))
            style.map("Requests.Treeview", background=[("selected", self.INFO_COLOR)],
                      foreground=[("selected", "white")])

            columns = ("ID", "Book Title", "Quantity", "Status", "Request Date")
            tree = ttk.Treeview(content, columns=columns, height=11, show="headings", style="Requests.Treeview")

            for col in columns:
                tree.heading(col, text=col)
                if col == "ID":
                    tree.column(col, width=40, anchor="center")
                elif col == "Quantity":
                    tree.column(col, width=70, anchor="center")
                elif col == "Status":
                    tree.column(col, width=100, anchor="center")
                else:
                    tree.column(col, width=150, anchor="w")

            for request in requests:
                status_text = request['status'].upper()
                title = request['title'][:20] if len(request['title']) > 20 else request['title']

                tree.insert('', tk.END, values=(
                    request['request_id'],
                    title,
                    request['quantity'],
                    status_text,
                    request['request_date'][:10]))

            tree.tag_configure("pending", foreground="#F39C12")
            tree.tag_configure("approved", foreground=self.SUCCESS_COLOR)
            tree.tag_configure("rejected", foreground=self.ACCENT_COLOR)

            tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

            scrollbar = ttk.Scrollbar(content, orient=tk.VERTICAL, command=tree.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            tree.configure(yscroll=scrollbar.set)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load requests: {str(e)}")

    def logout(self):
        if messagebox.askyesno("🚪 Logout", "Are you sure you want to logout?"):
            self.logout_callback()
