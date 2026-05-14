import sqlite3
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
import hashlib

class DatabaseEntity(ABC):
    def to_dict(self):
        pass
    def save(self, connection):
        pass

class User(DatabaseEntity):
    def __init__(self, username, password, role, user_id=None):
        self.__user_id = user_id
        self.__username = username
        self.__password = self.hash_password(password)
        self.__role = role
        self.created_at = datetime.now()

    def hash_password(self,password):
        return hashlib.sha256(password.encode()).hexdigest()

    def to_dict(self):
        return {
            "user_id": self.__user_id,
            "username": self.__username,
            "role": self.__role,
            "created_at": self.created_at
        }

    def save(self, connection):
        cursor = connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO users (
                    username,
                    password,
                    role,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                self.__username,
                self.__password,
                self.__role,
                self.created_at))
            connection.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise Exception("Username already exists")

class Book(DatabaseEntity):
    def __init__(self,title,author,isbn,quantity,book_id=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.quantity = quantity
        self.available_quantity = quantity
        self.created_at = datetime.now()

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "quantity": self.quantity,
            "available_quantity": self.available_quantity,
            "created_at": self.created_at
        }

    def save(self, connection):
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO books (
                title,
                author,
                isbn,
                quantity,
                available_quantity,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self.title,
            self.author,
            self.isbn,
            self.quantity,
            self.available_quantity,
            self.created_at))
        connection.commit()
        return cursor.lastrowid

class Transaction(DatabaseEntity):
    def __init__(self,user_id,book_id,transaction_type,quantity=1,transaction_id=None):
        self.transaction_id = transaction_id
        self.user_id = user_id
        self.book_id = book_id
        self.transaction_type = transaction_type
        self.quantity = quantity
        self.transaction_date = datetime.now()

        if transaction_type == "borrow":
            self.due_date = datetime.now() + timedelta(days=14)
        else:
            self.due_date = None

    def to_dict(self):
        return {
            "transaction_id": self.transaction_id,
            "user_id": self.user_id,
            "book_id": self.book_id,
            "transaction_type": self.transaction_type,
            "quantity": self.quantity,
            "transaction_date": self.transaction_date,
            "due_date": self.due_date
        }

    def save(self, connection):
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO transactions (
                user_id,
                book_id,
                transaction_type,
                quantity,
                transaction_date,
                due_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self.user_id,
            self.book_id,
            self.transaction_type,
            self.quantity,
            self.transaction_date,
            self.due_date))
        connection.commit()
        return cursor.lastrowid

class BookRequest(DatabaseEntity):
    def __init__(self,user_id,book_id,quantity=1,request_id=None,status="pending"):
        self.request_id = request_id
        self.user_id = user_id
        self.book_id = book_id
        self.quantity = quantity
        self.status = status
        self.request_date = datetime.now()

    def to_dict(self):
        return {
            "request_id": self.request_id,
            "user_id": self.user_id,
            "book_id": self.book_id,
            "quantity": self.quantity,
            "status": self.status,
            "request_date": self.request_date
        }

    def save(self, connection):
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO book_requests (
                user_id,
                book_id,
                quantity,
                status,
                request_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            self.user_id,
            self.book_id,
            self.quantity,
            self.status,
            self.request_date))
        connection.commit()
        return cursor.lastrowid

class DatabaseManager:
    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.connection = None
        self.connect()
        self.create_tables()

    def connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row

    def get_user_by_username(self, username):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM users
            WHERE username = ?
        """, (username,))

        user = cursor.fetchone()
        if user:
            return dict(user)
        return None

    def create_tables(self):
        cursor = self.connection.cursor()

        # USERS TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # BOOKS TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT UNIQUE NOT NULL,
                quantity INTEGER NOT NULL,
                available_quantity INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # TRANSACTIONS TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                due_date TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (book_id) REFERENCES books(book_id)
            )
        """)

        try:
            cursor.execute("""
                ALTER TABLE transactions
                ADD COLUMN quantity INTEGER DEFAULT 1
            """)
        except:
            pass

        # BOOK REQUESTS TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS book_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                status TEXT DEFAULT 'pending',
                request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (book_id) REFERENCES books(book_id)
            )
        """)
        self.connection.commit()

    def register_user(self, username, password, role):
        user = User(username, password, role)
        return user.save(self.connection)

    def authenticate_user(self, username, password):
        password_hash = hashlib.sha256(
            password.encode()
        ).hexdigest()

        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM users
            WHERE username = ?
            AND password = ?
        """, (
            username,
            password_hash
        ))

        user = cursor.fetchone()

        if user:
            return dict(user)

        return None

    def add_book(self,title,author,isbn,quantity):

        book = Book(
            title,
            author,
            isbn,
            quantity
        )

        return book.save(self.connection)

    def get_all_books(self):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM books
            ORDER BY title ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def search_books(self, search_term):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM books
            WHERE title LIKE ?
            OR author LIKE ?
            OR isbn LIKE ?
            ORDER BY title ASC
        """, (
            f"%{search_term}%",
            f"%{search_term}%",
            f"%{search_term}%"
        ))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def update_book(self,book_id,title,author,isbn,quantity):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT quantity, available_quantity
            FROM books
            WHERE book_id = ?
        """, (book_id,))

        current = cursor.fetchone()

        if not current:
            raise Exception("Book not found")

        old_quantity = current["quantity"]
        old_available = current["available_quantity"]
        difference = quantity - old_quantity

        new_available = old_available + difference

        if new_available < 0:
            new_available = 0

        if new_available > quantity:
            new_available = quantity

        cursor.execute("""
            UPDATE books
            SET
                title = ?,
                author = ?,
                isbn = ?,
                quantity = ?,
                available_quantity = ?
            WHERE book_id = ?
        """, (
            title,
            author,
            isbn,
            quantity,
            new_available,
            book_id
        ))

        self.connection.commit()

    def delete_book(self, book_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            DELETE FROM books
            WHERE book_id = ?
        """, (book_id,))
        self.connection.commit()

    def request_book(self,user_id,book_id,quantity=1):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT available_quantity
            FROM books
            WHERE book_id = ?
        """, (book_id,))

        book = cursor.fetchone()

        if not book:
            raise Exception("Book not found")

        if book["available_quantity"] < quantity:
            raise Exception(
                f"Only {book['available_quantity']} available"
            )

        request = BookRequest(
            user_id,
            book_id,
            quantity
        )
        request.save(self.connection)

    def get_all_book_requests(self):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT
                br.*,
                u.username,
                b.title
            FROM book_requests br
            JOIN users u
                ON br.user_id = u.user_id
            JOIN books b
                ON br.book_id = b.book_id
            ORDER BY br.request_date DESC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def get_user_requests(self, user_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT
                br.*,
                b.title,
                b.author,
                b.isbn
            FROM book_requests br
            JOIN books b
                ON br.book_id = b.book_id
            WHERE br.user_id = ?
            ORDER BY br.request_date DESC
        """, (user_id,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def approve_request(self, request_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM book_requests
            WHERE request_id = ?
        """, (request_id,))
        request = cursor.fetchone()

        if not request:
            raise Exception("Request not found")

        if request["status"] != "pending":
            raise Exception("Request already processed")

        user_id = request["user_id"]
        book_id = request["book_id"]
        quantity = request["quantity"]

        cursor.execute("""
            SELECT available_quantity
            FROM books
            WHERE book_id = ?
        """, (book_id,))

        book = cursor.fetchone()
        if not book:
            raise Exception("Book not found")

        if book["available_quantity"] < quantity:
            raise Exception("Not enough books available")

        transaction = Transaction(
            user_id,
            book_id,
            "borrow",
            quantity
        )

        transaction.save(self.connection)
        cursor.execute("""
            UPDATE books
            SET available_quantity =
                available_quantity - ?
            WHERE book_id = ?
        """, (
            quantity,
            book_id
        ))

        cursor.execute("""
            UPDATE book_requests
            SET status = 'approved'
            WHERE request_id = ?
        """, (request_id,))

        self.connection.commit()

    def reject_request(self, request_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE book_requests
            SET status = 'rejected'
            WHERE request_id = ?
        """, (request_id,))

        self.connection.commit()

    def cancel_request(self, request_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE book_requests
            SET status = 'cancelled'
            WHERE request_id = ?
        """, (request_id,))

        self.connection.commit()

    def get_user_borrowed_books(self, user_id):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT
                b.book_id,
                b.title,
                b.author,
                b.isbn,
                t.quantity,
                t.transaction_date,
                t.due_date
            FROM transactions t
            JOIN books b
                ON t.book_id = b.book_id

            WHERE t.user_id = ?
            AND t.transaction_type = 'borrow'

            AND NOT EXISTS (
                SELECT 1
                FROM transactions r
                WHERE r.user_id = t.user_id
                AND r.book_id = t.book_id
                AND r.transaction_type = 'return'
                AND r.transaction_date > t.transaction_date
            )

            ORDER BY t.transaction_date DESC
        """, (user_id,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def return_book(self,user_id,book_id,quantity=1):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE user_id = ?
            AND book_id = ?
            AND transaction_type = 'borrow'
            ORDER BY transaction_date DESC
            LIMIT 1
        """, (
            user_id,
            book_id
        ))

        borrow = cursor.fetchone()
        if not borrow:
            raise Exception(
                "No borrowed book found"
            )

        transaction = Transaction(
            user_id,
            book_id,
            "return",
            quantity
        )

        transaction.save(self.connection)
        cursor.execute("""
            UPDATE books
            SET available_quantity =
                available_quantity + ?
            WHERE book_id = ?
        """, (
            quantity,
            book_id
        ))

        self.connection.commit()

    def get_all_transactions(self):
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT
                t.*,
                u.username,
                b.title
            FROM transactions t
            JOIN users u
                ON t.user_id = u.user_id
            JOIN books b
                ON t.book_id = b.book_id
            ORDER BY t.transaction_date DESC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()]