import tkinter as tk
from tkinter import messagebox, filedialog

class ExcelClone:
    def __init__(self, root):
        self.root = root
        self.root.title("Excel Clone - Spread1 Format")

        # Menu
        menubar = tk.Menu(self.root)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Save", command=self.save)
        filemenu.add_command(label="Load", command=self.load)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.exit_app)
        menubar.add_cascade(label="File", menu=filemenu)
        self.root.config(menu=menubar)

        # Main Frame
        self.frame = tk.Frame(root)
        self.frame.pack(fill="both", expand=True)

        # Spread1 grid placeholder (simulate with Entry grid)
        self.rows = 20
        self.cols = 10
        self.cells = {}
        for r in range(self.rows):
            for c in range(self.cols):
                e = tk.Entry(self.frame, width=12)
                e.grid(row=r, column=c, sticky="nsew", padx=1, pady=1)
                self.cells[(r, c)] = e

        # Make columns expand evenly
        for c in range(self.cols):
            self.frame.columnconfigure(c, weight=1)
        for r in range(self.rows):
            self.frame.rowconfigure(r, weight=1)

    # ---------------- FILE OPERATIONS ----------------
    def save(self):
        data = {}
        for (r, c), entry in self.cells.items():
            data[f"{r},{c}"] = entry.get()
        path = filedialog.asksaveasfilename(defaultextension=".spread1",
                                            filetypes=[("Spread1 Files", "*.spread1")])
        if path:
            with open(path, "w") as f:
                for key, val in data.items():
                    f.write(f"{key}:{val}\n")
            messagebox.showinfo("Saved", f"Spreadsheet saved to {path}")

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("Spread1 Files", "*.spread1")])
        if path:
            with open(path) as f:
                for line in f:
                    key, val = line.strip().split(":", 1)
                    r, c = map(int, key.split(","))
                    if (r, c) in self.cells:
                        self.cells[(r, c)].delete(0, tk.END)
                        self.cells[(r, c)].insert(0, val)
            messagebox.showinfo("Loaded", f"Spreadsheet loaded from {path}")

    def exit_app(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.root.destroy()


# ---------- RUN ----------
root = tk.Tk()
ExcelClone(root)
root.mainloop()
