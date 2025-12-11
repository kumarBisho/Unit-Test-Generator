import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pyperclip
import ollama

from prompt_template import build_prompt


# -------------------------
# OFFLINE MODEL LIST
# -------------------------
OFFLINE_MODELS = [
    "starcoder2:3b",
    "mistral",
    "llama3.1:3b",
    "tinyllama",
]


# ======================================
# MAIN APPLICATION (Tkinter UI)
# ======================================
class UnitTestGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Offline AI Unit Test Generator (Ollama)")
        self.geometry("1100x750")
        self.create_widgets()

    # -------------------------
    # UI Layout
    # -------------------------
    def create_widgets(self):
        pad = 6

        # LEFT PANEL (Inputs)
        left = ttk.Frame(self)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=pad, pady=pad)

        # Method under test
        ttk.Label(left, text="Method under test (paste code):").pack(anchor="w")
        self.method_text = tk.Text(left, height=15)
        self.method_text.pack(fill=tk.BOTH, expand=False)

        # Mockable
        ttk.Label(left, text="Mockable calls (comma-separated):").pack(anchor="w")
        self.mockable_entry = ttk.Entry(left)
        self.mockable_entry.pack(fill=tk.X)

        # Non-mockable
        ttk.Label(left, text="Non-Mockable calls (comma-separated):").pack(anchor="w")
        self.non_mockable_entry = ttk.Entry(left)
        self.non_mockable_entry.pack(fill=tk.X)

        # Branches
        ttk.Label(left, text="Branches / Conditions:").pack(anchor="w")
        self.branches_entry = ttk.Entry(left)
        self.branches_entry.pack(fill=tk.X)

        # Exceptions
        ttk.Label(left, text="Exceptions:").pack(anchor="w")
        self.exceptions_entry = ttk.Entry(left)
        self.exceptions_entry.pack(fill=tk.X)

        # Parameters
        ttk.Label(left, text="Parameters & Types:").pack(anchor="w")
        self.params_entry = ttk.Entry(left)
        self.params_entry.pack(fill=tk.X)

        # Members
        ttk.Label(left, text="Member Variables Used:").pack(anchor="w")
        self.members_entry = ttk.Entry(left)
        self.members_entry.pack(fill=tk.X)

        # Test framework drop-down
        ttk.Label(left, text="Test Framework:").pack(anchor="w")
        self.framework_var = tk.StringVar(value="NUnit (C#)")
        frameworks = ["NUnit (C#)", "xUnit (C#)", "JUnit (Java)", "pytest (Python)"]
        self.framework_combo = ttk.Combobox(left, values=frameworks, textvariable=self.framework_var)
        self.framework_combo.pack(fill=tk.X)

        # Model selector (Offline models)
        ttk.Label(left, text="Local Model (Ollama):").pack(anchor="w")
        self.model_var = tk.StringVar(value=OFFLINE_MODELS[0])
        self.model_combo = ttk.Combobox(left, values=OFFLINE_MODELS, textvariable=self.model_var)
        self.model_combo.pack(fill=tk.X)

        # Buttons
        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill=tk.X, pady=10)

        ttk.Button(btn_frame, text="Generate", command=self.generate_tests).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="Load Method File", command=self.load_method_file).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=4)

        # RIGHT PANEL (Output)
        right = ttk.Frame(self)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=pad, pady=pad)

        ttk.Label(right, text="Generated Unit Tests:").pack(anchor="w")
        self.output_text = tk.Text(right, wrap=tk.NONE)
        self.output_text.pack(fill=tk.BOTH, expand=True)

        out_buttons = ttk.Frame(right)
        out_buttons.pack(fill=tk.X)

        ttk.Button(out_buttons, text="Copy", command=self.copy_output).pack(side=tk.LEFT, padx=4)
        ttk.Button(out_buttons, text="Save", command=self.save_output).pack(side=tk.LEFT, padx=4)


    # -------------------------
    # FILE OPERATIONS
    # -------------------------
    def load_method_file(self):
        path = filedialog.askopenfilename(
            title="Select Method File",
            filetypes=[("Text Files", "*.txt *.cs *.java *.py"), ("All Files", "*.*")]
        )
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.method_text.insert("1.0", f.read())

    def clear_all(self):
        self.method_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self.mockable_entry.delete(0, tk.END)
        self.non_mockable_entry.delete(0, tk.END)
        self.branches_entry.delete(0, tk.END)
        self.exceptions_entry.delete(0, tk.END)
        self.params_entry.delete(0, tk.END)
        self.members_entry.delete(0, tk.END)

    def copy_output(self):
        pyperclip.copy(self.output_text.get("1.0", tk.END))
        messagebox.showinfo("Copied", "Unit test copied to clipboard!")

    def save_output(self):
        content = self.output_text.get("1.0", tk.END)
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("Saved", f"Saved to {path}")


    # -------------------------
    # MAIN FUNCTION: GENERATE TESTS
    # -------------------------
    def generate_tests(self):
        method = self.method_text.get("1.0", tk.END).strip()
        if not method:
            messagebox.showerror("Missing Input", "Paste a method first!")
            return

        # Collect metadata
        prompt = build_prompt(
            method_code=method,
            mockable_calls=self.mockable_entry.get(),
            non_mockable_calls=self.non_mockable_entry.get(),
            branches=self.branches_entry.get(),
            exceptions=self.exceptions_entry.get(),
            parameters=self.params_entry.get(),
            member_usage=self.members_entry.get(),
            framework=self.framework_var.get(),
        )

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, "Generating using offline model...\n\n")
        self.update()

        model_name = self.model_var.get()

        try:
            response = ollama.chat(
                model=model_name,
                messages=[{"role": "user", "content": prompt}]
            )

            result = response["message"]["content"]
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, result)

        except Exception as e:
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, f"ERROR:\n{e}")
            print(e)


# -------------------------
# RUN APP
# -------------------------
if __name__ == "__main__":
    app = UnitTestGeneratorApp()
    app.mainloop()
