
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives import hashes
import secrets

MAGIC = b"FPU1"
SALT_SIZE = 16
NONCE_SIZE = 12


def generate_key(password, salt):
    kdf = Scrypt(
        salt=salt,
        length=32,
        n=2**14,
        r=8,
        p=1
    )
    return kdf.derive(password.encode("utf-8"))


def protect_file():

    password = password_entry.get()

    if len(password) < 8:
        messagebox.showwarning(
            "Password Required",
            "Use a password with at least 8 characters."
        )
        return

    file_path = filedialog.askopenfilename()

    if not file_path:
        return

    try:
        with open(file_path, "rb") as file:
            original_data = file.read()

        salt = secrets.token_bytes(SALT_SIZE)
        nonce = secrets.token_bytes(NONCE_SIZE)

        key = generate_key(password, salt)

        encrypted_data = AESGCM(key).encrypt(
            nonce,
            original_data,
            MAGIC
        )

        output_path = file_path + ".protected"

        with open(output_path, "xb") as file:
            file.write(
                MAGIC + salt + nonce + encrypted_data
            )

        messagebox.showinfo(
            "Success",
            "File protected successfully!\n\n"
            + output_path
            + "\n\nYour original file has been preserved."
        )

    except FileExistsError:
        messagebox.showerror(
            "File Exists",
            "The protected output file already exists."
        )

    except Exception as error:
        messagebox.showerror("Error", str(error))


def restore_file():

    password = password_entry.get()

    if not password:
        messagebox.showwarning(
            "Password Required",
            "Please enter your password."
        )
        return

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Protected Files", "*.protected"),
            ("All Files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        with open(file_path, "rb") as file:
            content = file.read()

        header_size = len(MAGIC) + SALT_SIZE + NONCE_SIZE

        if len(content) < header_size + 16:
            raise ValueError("Invalid or incomplete protected file.")

        if content[:4] != MAGIC:
            raise ValueError("This is not a supported protected file.")

        salt = content[4:20]
        nonce = content[20:32]
        encrypted_data = content[32:]

        key = generate_key(password, salt)

        original_data = AESGCM(key).decrypt(
            nonce,
            encrypted_data,
            MAGIC
        )

        output_path = filedialog.asksaveasfilename(
            title="Save restored file",
            initialfile=os.path.basename(
                file_path[:-len(".protected")]
                if file_path.endswith(".protected")
                else file_path + ".restored"
            )
        )

        if not output_path:
            return

        with open(output_path, "xb") as file:
            file.write(original_data)

        messagebox.showinfo(
            "Success",
            "File restored successfully!\n\n" + output_path
        )

    except FileExistsError:
        messagebox.showerror(
            "File Exists",
            "Choose a new output filename."
        )

    except Exception:
        messagebox.showerror(
            "Restoration Failed",
            "Incorrect password or damaged protected file."
        )


def clear_password():
    password_entry.delete(0, tk.END)


# Main window

root = tk.Tk()
root.title("File Protection Utility")
root.geometry("600x430")
root.configure(bg="#F1F5F9")

title = tk.Label(
    root,
    text="FILE PROTECTION UTILITY",
    font=("Arial", 20, "bold"),
    bg="#F1F5F9",
    fg="#183153"
)
title.pack(pady=25)

description = tk.Label(
    root,
    text="Protect your files with password-based encryption",
    font=("Arial", 11),
    bg="#F1F5F9"
)
description.pack(pady=5)

password_label = tk.Label(
    root,
    text="Enter Password:",
    font=("Arial", 11, "bold"),
    bg="#F1F5F9"
)
password_label.pack(pady=(20, 5))

password_entry = tk.Entry(
    root,
    show="*",
    width=35,
    font=("Arial", 12)
)
password_entry.pack(pady=5)

protect_button = tk.Button(
    root,
    text="Protect File",
    command=protect_file,
    bg="#2457A7",
    fg="white",
    font=("Arial", 12, "bold"),
    width=22,
    pady=8
)
protect_button.pack(pady=12)

restore_button = tk.Button(
    root,
    text="Restore File",
    command=restore_file,
    bg="#16845B",
    fg="white",
    font=("Arial", 12, "bold"),
    width=22,
    pady=8
)
restore_button.pack(pady=8)

clear_button = tk.Button(
    root,
    text="Clear Password",
    command=clear_password,
    font=("Arial", 10),
    width=18
)
clear_button.pack(pady=8)

footer = tk.Label(
    root,
    text="Secure File Storage | Python Encryption Project",
    bg="#F1F5F9",
    fg="gray",
    font=("Arial", 9)
)
footer.pack(side=tk.BOTTOM, pady=15)

root.mainloop()
