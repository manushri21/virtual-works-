
import tkinter as tk
from tkinter import messagebox
import hashlib
import time

# Demo account
USERNAME = "admin"

# Demo password: Admin@123
PASSWORD_HASH = hashlib.sha256(
    "Admin@123".encode()
).hexdigest()

MAX_ATTEMPTS = 3
LOCK_TIME = 30

attempts = 0
locked_until = 0
timer_job = None


def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def update_status(message, color="black"):
    status_label.config(
        text=message,
        fg=color
    )


def login():

    global attempts, locked_until

    current_time = time.monotonic()

    # Check temporary lock
    if current_time < locked_until:
        remaining = int(locked_until - current_time + 0.999)
        update_status(
            f"Account locked. Try again in {remaining} seconds.",
            "red"
        )
        return

    entered_username = username_entry.get()
    entered_password = password_entry.get()

    if not entered_username or not entered_password:
        update_status(
            "Please enter username and password.",
            "orange"
        )
        return

    # Verify credentials
    if (
        entered_username == USERNAME
        and hash_password(entered_password) == PASSWORD_HASH
    ):

        attempts = 0
        password_entry.delete(0, tk.END)

        update_status(
            "Login successful! Access granted.",
            "green"
        )

        messagebox.showinfo(
            "Login Successful",
            "Welcome! You have logged in successfully."
        )

    else:

        attempts += 1
        remaining = MAX_ATTEMPTS - attempts

        password_entry.delete(0, tk.END)

        if attempts >= MAX_ATTEMPTS:

            locked_until = time.monotonic() + LOCK_TIME

            update_status(
                "Too many failed attempts! Account locked.",
                "red"
            )

            start_countdown()

        else:

            update_status(
                f"Incorrect credentials! "
                f"{remaining} attempts remaining.",
                "red"
            )


def start_countdown():

    global timer_job

    current_time = time.monotonic()
    remaining = int(locked_until - current_time + 0.999)

    if remaining > 0:

        update_status(
            f"Account temporarily locked: {remaining} seconds",
            "red"
        )

        timer_job = root.after(
            1000,
            start_countdown
        )

    else:

        unlock_account()


def unlock_account():

    global attempts, locked_until, timer_job

    attempts = 0
    locked_until = 0
    timer_job = None

    update_status(
        "Account unlocked. You can try logging in again.",
        "green"
    )


def clear_fields():

    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)

    update_status("Enter your login details.")


# Main window

root = tk.Tk()

root.title("Login Attempt Control System")
root.geometry("500x430")
root.configure(bg="#F1F5F9")
root.resizable(False, False)

title = tk.Label(
    root,
    text="SECURE LOGIN SYSTEM",
    font=("Arial", 20, "bold"),
    bg="#F1F5F9",
    fg="#183153"
)
title.pack(pady=25)

description = tk.Label(
    root,
    text="Login protection through attempt control",
    font=("Arial", 10),
    bg="#F1F5F9"
)
description.pack(pady=5)

username_label = tk.Label(
    root,
    text="Username",
    font=("Arial", 11, "bold"),
    bg="#F1F5F9"
)
username_label.pack(pady=(20, 5))

username_entry = tk.Entry(
    root,
    width=30,
    font=("Arial", 12)
)
username_entry.pack(pady=5)

password_label = tk.Label(
    root,
    text="Password",
    font=("Arial", 11, "bold"),
    bg="#F1F5F9"
)
password_label.pack(pady=(15, 5))

password_entry = tk.Entry(
    root,
    width=30,
    show="*",
    font=("Arial", 12)
)
password_entry.pack(pady=5)

login_button = tk.Button(
    root,
    text="LOGIN",
    command=login,
    bg="#2457A7",
    fg="white",
    font=("Arial", 11, "bold"),
    width=20,
    pady=8
)
login_button.pack(pady=15)

clear_button = tk.Button(
    root,
    text="CLEAR",
    command=clear_fields,
    width=15
)
clear_button.pack(pady=3)

status_label = tk.Label(
    root,
    text="Enter your login details.",
    font=("Arial", 10, "bold"),
    bg="#F1F5F9"
)
status_label.pack(pady=15)

footer = tk.Label(
    root,
    text="Maximum Attempts: 3 | Lock Duration: 30 Seconds",
    font=("Arial", 9),
    fg="gray",
    bg="#F1F5F9"
)
footer.pack(side=tk.BOTTOM, pady=12)

root.mainloop()
