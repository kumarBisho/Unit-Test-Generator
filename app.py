import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pyperclip
from dotenv import load_dotenv
from openai import OpenAI
from prompt_template import build_prompt


# Load .env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL") or "gpt-4.1"

if not OPENAI_API_KEY:
    # we won't crash but will show message when generating
    print("WARNING: OPENAI_API_KEY not set. Put it in a .env file or env var.")

OpenAI.api_key = OPENAI_API_KEY

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class UnitTestGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Unit Test Generator (Simple)")
        self.geometry("1000x700")
        self.create_widgets()

    def create_widgets(self):
        pad = 6
        # Frame: left inputs
        left = ttk.Frame(self)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=pad, pady=pad)

        # Method textbox
        ttk.Label(left, text="Method under test (paste code)").pack(anchor="w")
        self.method_text = tk.Text(left, height=18, wrap=tk.NONE)
        self.method_text.pack(fill=tk.BOTH, expand=False)

        # Mockable / Non-mockable
        row = ttk.Frame(left)
        row.pack(fill=tk.X, pady=4)
        ttk.Label(row, text="Mockable calls (comma-separated)").pack(anchor="w")
        self.mockable_entry = ttk.Entry(row)
        self.mockable_entry.pack(fill=tk.X)

        ttk.Label(row, text="Non-mockable calls (comma-separated)").pack(anchor="w")
        self.non_mockable_entry = ttk.Entry(row)
        self.non_mockable_entry.pack(fill=tk.X)

        # Metadata
        ttk.Label(left, text="Branches / Conditions (comma-separated)").pack(anchor="w")
        self.branches_entry = ttk.Entry(left)
        self.branches_entry.pack(fill=tk.X)
        ttk.Label(left, text="Exceptions to exercise (comma-separated)").pack(anchor="w")
        self.exceptions_entry = ttk.Entry(left)
        self.exceptions_entry.pack(fill=tk.X)
        ttk.Label(left, text="Parameters & types (comma-separated)").pack(anchor="w")
        self.params_entry = ttk.Entry(left)
        self.params_entry.pack(fill=tk.X)
        ttk.Label(left, text="Member variables used (comma-separated)").pack(anchor="w")
        self.members_entry = ttk.Entry(left)
        self.members_entry.pack(fill=tk.X)

        # Framework selection
        frm = ttk.Frame(left)
        frm.pack(fill=tk.X, pady=6)
        ttk.Label(frm, text="Select test framework:").pack(side=tk.LEFT)
        self.framework_var = tk.StringVar(value="NUnit (C#)")
        frameworks = ["NUnit (C#)", "xUnit (C#)", "JUnit (Java)", "pytest (Python)"]
        self.framework_combo = ttk.Combobox(frm, values=frameworks, state="readonly", textvariable=self.framework_var)
        self.framework_combo.pack(side=tk.LEFT, padx=6)

        # Buttons
        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill=tk.X, pady=8)
        gen_btn = ttk.Button(btn_frame, text="Generate Unit Tests", command=self.generate_tests)
        gen_btn.pack(side=tk.LEFT, padx=6)

        load_btn = ttk.Button(btn_frame, text="Load Method from File", command=self.load_method_file)
        load_btn.pack(side=tk.LEFT, padx=6)

        clear_btn = ttk.Button(btn_frame, text="Clear All", command=self.clear_all)
        clear_btn.pack(side=tk.LEFT, padx=6)


        # Frame: right output
        right = ttk.Frame(self)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=pad, pady=pad)
        ttk.Label(right, text="Generated Unit Tests").pack(anchor="w")

        # Output text area with scrollbar
        self.output_text = tk.Text(right, wrap=tk.NONE)
        self.output_text.pack(fill=tk.BOTH, expand=True)

        out_btn_row = ttk.Frame(right)
        out_btn_row.pack(fill=tk.X, pady=6)
        copy_btn = ttk.Button(out_btn_row, text="Copy to Clipboard", command=self.copy_output)
        copy_btn.pack(side=tk.LEFT, padx=6)
        save_btn = ttk.Button(out_btn_row, text="Save to File", command=self.save_output)
        save_btn.pack(side=tk.LEFT, padx=6)

    def load_method_file(self):
        path = filedialog.askopenfilename(title="Open method file", filetypes=[("Text files", "*.txt;*.cs;*.java;*.py"), ("All files", "*.*")])
        if path:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.method_text.delete("1.0", tk.END)
            self.method_text.insert(tk.END, content)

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
        content = self.output_text.get("1.0", tk.END)
        pyperclip.copy(content)
        messagebox.showinfo("Copied", "Output copied to clipboard")

    def save_output(self):
        text = self.output_text.get("1.0", tk.END)
        if not text.strip():
            messagebox.showwarning("No content", "Nothing to save")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("C# files", "*.cs"), ("Java files", "*.java"), ("Python files", "*.py")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo("Saved", f"Saved to {path}")

    def generate_tests(self):
        method_code = self.method_text.get("1.0", tk.END).strip()
        if not method_code:
            messagebox.showwarning("Input required", "Please paste the method under test.")
            return

        mockable = self.mockable_entry.get().strip()
        non_mockable = self.non_mockable_entry.get().strip()
        branches = self.branches_entry.get().strip()
        exceptions = self.exceptions_entry.get().strip()
        params = self.params_entry.get().strip()
        members = self.members_entry.get().strip()
        framework = self.framework_var.get()

        prompt = build_prompt(
            method_code=method_code,
            mockable_calls=mockable,
            non_mockable_calls=non_mockable,
            branches=branches,
            exceptions=exceptions,
            parameters=params,
            member_usage=members,
            framework=framework
        )

        # UI feedback
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, "Generating unit tests...\n")
        self.update()

        try:
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You write professional, production-ready unit tests."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1200
            )

            text = response.choices[0].message.content
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, text)

        except Exception as e:
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, f"ERROR:\n{e}")
            print(e)


if __name__ == "__main__":
    app = UnitTestGeneratorApp()
    app.mainloop()