import tkinter as tk
from tkinter import ttk, colorchooser, messagebox
import math
import ast
import operator
import json
import os

APP_NAME = "ProCalc 2.0"

CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".procalc")
SETTINGS_FILE = os.path.join(CONFIG_DIR, "settings.json")
HISTORY_FILE = os.path.join(CONFIG_DIR, "history.json")

THEMES = {
    "Mint Dark": {
        "bg": "#171D1B",
        "panel": "#222C27",
        "button": "#29332E",
        "accent": "#B9E8CD",
        "text": "#E0EAE3",
        "muted": "#9BCFB0"
    },
    "Mint Light": {
        "bg": "#EAF5EE",
        "panel": "#D7EBDD",
        "button": "#C4DFCD",
        "accent": "#38865A",
        "text": "#193B2A",
        "muted": "#477D5B"
    },
    "Lavender Dark": {
        "bg": "#211D2B",
        "panel": "#30283D",
        "button": "#40364F",
        "accent": "#D5B8F2",
        "text": "#F1E9F8",
        "muted": "#BCA0D8"
    },
    "Ocean Dark": {
        "bg": "#15232D",
        "panel": "#203440",
        "button": "#2C4553",
        "accent": "#91D8E8",
        "text": "#E3F3F7",
        "muted": "#9ACBD6"
    },
    "Rose Dark": {
        "bg": "#2A1D23",
        "panel": "#3A2931",
        "button": "#4A333D",
        "accent": "#F0B6C7",
        "text": "#F8E9ED",
        "muted": "#D6A0B1"
    }
}

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save_json(path, data):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Safe mathematical expression evaluator
BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}

UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}

FUNCTIONS = {
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "factorial": math.factorial
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e
}

def safe_calculate(expression):
    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("^", "**")
    expression = expression.replace("π", "pi")

    # Convert a trailing percentage into division by 100
    import re
    expression = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", expression)

    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid value")

        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError("Unknown name")

        if isinstance(node, ast.BinOp):
            op = type(node.op)
            if op not in BIN_OPS:
                raise ValueError("Unsupported operation")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op == ast.Pow and abs(right) > 1000:
                raise ValueError("Power is too large")

            result = BIN_OPS[op](left, right)

            if abs(result) > 1e100:
                raise ValueError("Result is too large")

            return result

        if isinstance(node, ast.UnaryOp):
            op = type(node.op)
            if op not in UNARY_OPS:
                raise ValueError("Invalid operation")
            return UNARY_OPS[op](evaluate(node.operand))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            name = node.func.id

            if name not in FUNCTIONS:
                raise ValueError("Unknown function")

            if len(node.args) != 1:
                raise ValueError("One argument required")

            value = evaluate(node.args[0])

            if name == "factorial":
                if value < 0 or int(value) != value or value > 170:
                    raise ValueError("Invalid factorial")

            return FUNCTIONS[name](value)

        raise ValueError("Invalid expression")

    result = evaluate(tree)

    if not math.isfinite(result):
        raise ValueError("Invalid result")

    return result


class ProCalc:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("420x650")
        self.root.minsize(360, 550)

        self.settings = load_json(SETTINGS_FILE, {})
        self.history = load_json(HISTORY_FILE, [])

        theme_name = self.settings.get("theme", "Mint Dark")
        self.theme = THEMES.get(theme_name, THEMES["Mint Dark"]).copy()

        self.expression = tk.StringVar()
        self.status = tk.StringVar(value="Ready")

        self.create_interface()
        self.apply_theme()

        self.root.bind("<Return>", lambda e: self.calculate())
        self.root.bind("<KP_Enter>", lambda e: self.calculate())
        self.root.bind("<BackSpace>", lambda e: self.backspace())
        self.root.bind("<Escape>", lambda e: self.clear())
        self.root.bind("<Key>", self.keyboard_input)

    def create_interface(self):
        self.main = tk.Frame(self.root)
        self.main.pack(fill="both", expand=True, padx=14, pady=14)

        header = tk.Frame(self.main)
        header.pack(fill="x", pady=(0, 12))

        self.heading = tk.Label(
            header, text="ProCalc",
            font=("Segoe UI", 23, "bold")
        )
        self.heading.pack(side="left")

        self.theme_button = tk.Button(
            header, text="⚙ Theme",
            command=self.open_theme,
            relief="flat", padx=12, pady=7
        )
        self.theme_button.pack(side="right")

        display_frame = tk.Frame(self.main, padx=12, pady=12)
        display_frame.pack(fill="x", pady=(0, 12))

        self.display = tk.Entry(
            display_frame,
            textvariable=self.expression,
            font=("Segoe UI", 23),
            justify="right",
            relief="flat",
            bd=0
        )
        self.display.pack(fill="x", ipady=12)

        self.status_label = tk.Label(
            display_frame,
            textvariable=self.status,
            anchor="e",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(fill="x", pady=(5, 0))

        self.buttons_frame = tk.Frame(self.main)
        self.buttons_frame.pack(fill="both", expand=True)

        buttons = [
            ["sin", "cos", "tan", "⌫", "AC"],
            ["√", "log", "ln", "(", ")"],
            ["x²", "xʸ", "π", "e", "÷"],
            ["7", "8", "9", "×", "−"],
            ["4", "5", "6", "+", "%"],
            ["1", "2", "3", "±", "."],
            ["0", "00", "!", "=", "="]
        ]

        for r, row in enumerate(buttons):
            for c, label in enumerate(row):
                if r == 6 and c == 4:
                    continue

                btn = tk.Button(
                    self.buttons_frame,
                    text=label,
                    font=("Segoe UI", 13, "bold"),
                    relief="flat",
                    bd=0,
                    command=lambda x=label: self.press(x)
                )
                btn.grid(
                    row=r, column=c,
                    sticky="nsew",
                    padx=3, pady=3,
                    ipady=11
                )

        for c in range(5):
            self.buttons_frame.columnconfigure(c, weight=1)

        for r in range(7):
            self.buttons_frame.rowconfigure(r, weight=1)

        history_header = tk.Frame(self.main)
        history_header.pack(fill="x", pady=(12, 5))

        self.history_title = tk.Label(
            history_header,
            text="History",
            font=("Segoe UI", 12, "bold")
        )
        self.history_title.pack(side="left")

        self.clear_history_button = tk.Button(
            history_header,
            text="Clear history",
            relief="flat",
            command=self.clear_history
        )
        self.clear_history_button.pack(side="right")

        self.history_box = tk.Listbox(
            self.main,
            height=4,
            font=("Segoe UI", 10),
            relief="flat",
            bd=0
        )
        self.history_box.pack(fill="x")
        self.history_box.bind("<Double-Button-1>", self.use_history)

        self.refresh_history()

    def apply_theme(self):
        t = self.theme
        self.root.configure(bg=t["bg"])
        self.main.configure(bg=t["bg"])
        self.buttons_frame.configure(bg=t["bg"])

        for widget in self.main.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.configure(bg=t["bg"])
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        child.configure(bg=t["panel"])

        self.heading.configure(bg=t["bg"], fg=t["accent"])
        self.theme_button.configure(
            bg=t["button"], fg=t["accent"],
            activebackground=t["accent"],
            activeforeground=t["bg"]
        )

        self.display.configure(
            bg=t["panel"], fg=t["text"],
            insertbackground=t["accent"]
        )

        self.status_label.configure(bg=t["panel"], fg=t["muted"])

        for btn in self.buttons_frame.winfo_children():
            label = btn.cget("text")
            special = label in ("=", "AC", "⌫")

            btn.configure(
                bg=t["accent"] if special else t["button"],
                fg=t["bg"] if special else t["text"],
                activebackground=t["muted"],
                activeforeground=t["bg"],
                cursor="hand2"
            )

        self.history_title.configure(bg=t["bg"], fg=t["accent"])
        self.clear_history_button.configure(
            bg=t["button"], fg=t["text"],
            activebackground=t["accent"]
        )
        self.history_box.configure(
            bg=t["panel"], fg=t["text"],
            selectbackground=t["accent"],
            selectforeground=t["bg"]
        )

    def press(self, key):
        if key == "AC":
            self.clear()
        elif key == "⌫":
            self.backspace()
        elif key == "=":
            self.calculate()
        elif key == "±":
            self.toggle_sign()
        elif key == "√":
            self.add_text("sqrt(")
        elif key == "x²":
            self.add_text("^2")
        elif key == "xʸ":
            self.add_text("^")
        elif key == "π":
            self.add_text("π")
        elif key == "e":
            self.add_text("e")
        elif key == "−":
            self.add_text("-")
        elif key == "×":
            self.add_text("×")
        elif key == "÷":
            self.add_text("÷")
        elif key == "!":
            self.add_text("factorial(")
        elif key in ("sin", "cos", "tan", "log", "ln"):
            self.add_text(key + "(")
        else:
            self.add_text(key)

    def add_text(self, value):
        self.display.insert(tk.INSERT, value)
        self.display.focus_set()
        self.status.set("Ready")

    def clear(self):
        self.expression.set("")
        self.status.set("Ready")
        self.display.focus_set()

    def backspace(self):
        try:
            pos = self.display.index(tk.INSERT)
            if pos > 0:
                self.display.delete(pos - 1, pos)
        except:
            text = self.expression.get()
            self.expression.set(text[:-1])

        self.display.focus_set()

    def toggle_sign(self):
        text = self.expression.get()
        if text:
            self.expression.set("-(" + text + ")")
        self.display.focus_set()

    def calculate(self):
        text = self.expression.get().strip()

        if not text:
            return

        try:
            result = safe_calculate(text)

            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 12)

            self.history.insert(0, f"{text} = {result}")
            self.history = self.history[:100]
            save_json(HISTORY_FILE, self.history)

            self.expression.set(str(result))
            self.status.set("Calculation successful")
            self.refresh_history()

        except ZeroDivisionError:
            self.show_error("Cannot divide by zero")
        except Exception as error:
            self.show_error(str(error))

        self.display.focus_set()

    def show_error(self, message):
        self.status.set("Error: " + message)
        self.status_label.configure(fg="#FF7777")

    def refresh_history(self):
        self.history_box.delete(0, tk.END)
        for item in self.history:
            self.history_box.insert(tk.END, item)

    def clear_history(self):
        self.history = []
        save_json(HISTORY_FILE, self.history)
        self.refresh_history()

    def use_history(self, event=None):
        selection = self.history_box.curselection()
        if selection:
            item = self.history[selection[0]]
            expression = item.split(" = ")[0]
            self.expression.set(expression)

    def keyboard_input(self, event):
        if event.keysym in ("Return", "BackSpace", "Escape"):
            return

        if event.char in "0123456789.+-*/()%":
            self.status.set("Ready")

    def open_theme(self):
        window = tk.Toplevel(self.root)
        window.title("Theme Studio")
        window.geometry("330x430")
        window.resizable(False, False)
        window.configure(bg=self.theme["bg"])

        tk.Label(
            window, text="Theme Studio",
            font=("Segoe UI", 17, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        ).pack(pady=15)

        selected = tk.StringVar(value="Custom")

        theme_names = list(THEMES.keys())

        saved_theme = self.settings.get("theme", "Mint Dark")
        selected.set(saved_theme)

        combo = ttk.Combobox(
            window, textvariable=selected,
            values=theme_names,
            state="readonly"
        )
        combo.pack(fill="x", padx=20, pady=10)

        def choose_theme(event=None):
            name = selected.get()
            if name in THEMES:
                self.theme = THEMES[name].copy()
                self.settings["theme"] = name
                save_json(SETTINGS_FILE, self.settings)
                self.apply_theme()
                window.configure(bg=self.theme["bg"])

        combo.bind("<<ComboboxSelected>>", choose_theme)

        def choose_color(key):
            color = colorchooser.askcolor(
                color=self.theme[key],
                title="Choose " + key + " color"
            )[1]

            if color:
                self.theme[key] = color
                self.settings["custom_theme"] = self.theme
                self.settings["theme"] = "Custom"
                save_json(SETTINGS_FILE, self.settings)
                selected.set("Custom")
                self.apply_theme()

        colors = [
            ("Background", "bg"),
            ("Panel", "panel"),
            ("Buttons", "button"),
            ("Accent", "accent"),
            ("Text", "text"),
            ("Muted text", "muted")
        ]

        for label, key in colors:
            tk.Button(
                window,
                text="Change " + label,
                command=lambda k=key: choose_color(k),
                bg=self.theme["button"],
                fg=self.theme["text"],
                relief="flat",
                pady=8
            ).pack(fill="x", padx=25, pady=4)

        def reset():
            self.theme = THEMES["Mint Dark"].copy()
            self.settings = {"theme": "Mint Dark"}
            save_json(SETTINGS_FILE, self.settings)
            selected.set("Mint Dark")
            self.apply_theme()

        tk.Button(
            window, text="Reset default theme",
            command=reset,
            bg=self.theme["accent"],
            fg=self.theme["bg"],
            relief="flat",
            pady=9
        ).pack(fill="x", padx=25, pady=15)


if __name__ == "__main__":
    root = tk.Tk()
    app = ProCalc(root)
    root.mainloop()
