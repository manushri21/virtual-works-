
import tkinter as tk
from tkinter import messagebox, scrolledtext
import re
from urllib.parse import urlparse

URGENT_WORDS = [
    "urgent", "act now", "immediate action",
    "account will be closed", "suspended",
    "verify immediately", "final warning"
]

PASSWORD_WORDS = [
    "password", "login details", "otp",
    "verification code", "security code"
]

SENSITIVE_WORDS = [
    "bank account", "credit card", "debit card",
    "cvv", "aadhaar", "pan number",
    "passport", "personal information"
]

PAYMENT_WORDS = [
    "send money", "wire transfer",
    "gift card", "pay immediately"
]

SHORTENERS = [
    "bit.ly", "tinyurl.com", "t.co",
    "goo.gl", "cutt.ly"
]


def analyze_email(email):

    score = 0
    findings = []

    text = email.lower()

    def check_words(words, title, points):
        nonlocal score

        found = [word for word in words if word in text]

        if found:
            score += points
            findings.append(title + ": " + ", ".join(found))

    check_words(
        URGENT_WORDS,
        "Urgent language",
        20
    )

    check_words(
        PASSWORD_WORDS,
        "Possible password or OTP request",
        30
    )

    check_words(
        SENSITIVE_WORDS,
        "Sensitive information request",
        25
    )

    check_words(
        PAYMENT_WORDS,
        "Suspicious payment request",
        25
    )

    urls = re.findall(
        r'https?://[^\s]+|www\.[^\s]+',
        email
    )

    for url in urls:
        clean_url = url.rstrip(".,!?;)")
        parsed = urlparse(
            clean_url if "://" in clean_url
            else "http://" + clean_url
        )

        domain = parsed.hostname or ""

        if domain in SHORTENERS:
            score += 20
            findings.append(
                "Shortened suspicious link: " + clean_url
            )

        elif not clean_url.startswith("https://"):
            score += 20
            findings.append(
                "Link requires checking: " + clean_url
            )

    score = min(score, 100)

    if score >= 60:
        risk = "HIGH RISK"
        advice = "Do not click links or share information. Verify the sender independently."

    elif score >= 30:
        risk = "MEDIUM RISK"
        advice = "Be careful. Verify the sender and check the message."

    else:
        risk = "LOWER RISK"
        advice = "No major warning patterns detected. This does not guarantee safety."

    return score, risk, findings, advice


def check_email():

    email = email_box.get("1.0", tk.END).strip()

    if not email:
        messagebox.showwarning(
            "Warning",
            "Please enter an email message."
        )
        return

    score, risk, findings, advice = analyze_email(email)

    result_box.config(state=tk.NORMAL)
    result_box.delete("1.0", tk.END)

    result_box.insert(
        tk.END,
        f"EMAIL ANALYSIS RESULT\n\n"
        f"Risk Level: {risk}\n"
        f"Risk Score: {score}/100\n\n"
    )

    if findings:
        result_box.insert(tk.END, "Detected Issues:\n")

        for finding in findings:
            result_box.insert(
                tk.END,
                "- " + finding + "\n"
            )
    else:
        result_box.insert(
            tk.END,
            "No configured warning patterns found.\n"
        )

    result_box.insert(
        tk.END,
        "\nRecommendation:\n" + advice
    )

    result_box.insert(
        tk.END,
        "\n\nNote: This is a rule-based prototype, "
        "not a guarantee that an email is safe."
    )

    result_box.config(state=tk.DISABLED)


def clear_text():

    email_box.delete("1.0", tk.END)

    result_box.config(state=tk.NORMAL)
    result_box.delete("1.0", tk.END)
    result_box.config(state=tk.DISABLED)


# Main application window

root = tk.Tk()

root.title("Email Risk Analyzer")
root.geometry("800x650")
root.configure(bg="#F2F5FA")

title = tk.Label(
    root,
    text="EMAIL RISK ANALYZER",
    font=("Arial", 22, "bold"),
    bg="#F2F5FA",
    fg="#183153"
)

title.pack(pady=20)

description = tk.Label(
    root,
    text="Scan email messages and identify suspicious patterns",
    font=("Arial", 11),
    bg="#F2F5FA"
)

description.pack(pady=5)

email_box = scrolledtext.ScrolledText(
    root,
    height=12,
    width=85,
    font=("Arial", 10)
)

email_box.pack(padx=20, pady=15)

button_frame = tk.Frame(root, bg="#F2F5FA")
button_frame.pack(pady=10)

analyze_button = tk.Button(
    button_frame,
    text="Analyze Email",
    command=check_email,
    bg="#2457A7",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=20,
    pady=8
)

analyze_button.pack(side=tk.LEFT, padx=10)

clear_button = tk.Button(
    button_frame,
    text="Clear",
    command=clear_text,
    font=("Arial", 11),
    padx=20,
    pady=8
)

clear_button.pack(side=tk.LEFT, padx=10)

result_box = scrolledtext.ScrolledText(
    root,
    height=14,
    width=85,
    font=("Arial", 10),
    state=tk.DISABLED
)

result_box.pack(padx=20, pady=15)

footer = tk.Label(
    root,
    text="Email Security Awareness Project",
    bg="#F2F5FA",
    fg="gray",
    font=("Arial", 9)
)

footer.pack(pady=5)

root.mainloop()
