import tkinter as tk
from tkinter import filedialog, messagebox, font

class Notepad:
    def __init__(self, root):
        self.root = root
        self.root.title("Notepad")
        self.filepath = None

        # default font
        self.current_font = font.Font(family="Arial", size=12)

        # Text area
        self.text = tk.Text(root, wrap="word", undo=True, font=self.current_font)
        self.text.pack(fill="both", expand=True)

        # Scrollbar
        scroll = tk.Scrollbar(self.text)
        scroll.pack(side="right", fill="y")
        self.text.config(yscrollcommand=scroll.set)
        scroll.config(command=self.text.yview)

        self.make_menu()
        self.bind_shortcuts()

    # ---------- MENU ----------
    def make_menu(self):
        menubar = tk.Menu(self.root)

        # File menu
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="New", command=self.new_file)
        filemenu.add_command(label="Open", command=self.open_file)
        filemenu.add_command(label="Save", command=self.save_file)
        filemenu.add_command(label="Save As", command=self.save_as)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.exit_app)

        # Format menu
        formatmenu = tk.Menu(menubar, tearoff=0)
        formatmenu.add_command(label="Font Family", command=self.change_font)
        formatmenu.add_command(label="Font Size", command=self.change_size)
        formatmenu.add_separator()
        formatmenu.add_command(label="Toggle Bold", command=self.toggle_bold)
        formatmenu.add_command(label="Toggle Italic", command=self.toggle_italic)

        menubar.add_cascade(label="File", menu=filemenu)
        menubar.add_cascade(label="Format", menu=formatmenu)

        self.root.config(menu=menubar)

    # ---------- SHORTCUTS ----------
    def bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-q>", lambda e: self.exit_app())

    # ---------- FILE ----------
    def new_file(self):
        if self.confirm_discard():
            self.text.delete(1.0, tk.END)
            self.filepath = None
            self.root.title("Notepad")

    def open_file(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename()
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.text.delete(1.0, tk.END)
                self.text.insert(tk.END, f.read())
            self.filepath = path
            self.root.title(f"Notepad - {path}")

    def save_file(self):
        if not self.filepath:
            self.save_as()
        else:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(self.text.get(1.0, tk.END))

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            self.filepath = path
            self.save_file()
            self.root.title(f"Notepad - {path}")

    def exit_app(self):
        if self.confirm_discard():
            self.root.destroy()

    def confirm_discard(self):
        return messagebox.askyesno("Confirm", "Discard unsaved changes?")

    # ---------- FONT PICKER ----------
    def change_font(self):
        win = tk.Toplevel(self.root)
        win.title("Choose Font")
        win.geometry("300x400")

        tk.Label(win, text="Select Font:").pack()

        listbox = tk.Listbox(win)
        listbox.pack(fill="both", expand=True, padx=10, pady=10)

        fonts = sorted(font.families())
        for f in fonts:
            listbox.insert(tk.END, f)

        def select_font():
            selected = listbox.get(tk.ACTIVE)
            if selected:
                self.current_font.config(family=selected)
                win.destroy()

        tk.Button(win, text="Apply", command=select_font).pack(pady=5)

    # ---------- SIZE PICKER ----------
    def change_size(self):
        win = tk.Toplevel(self.root)
        win.title("Choose Size")
        win.geometry("200x300")

        tk.Label(win, text="Select Size:").pack()

        listbox = tk.Listbox(win)
        listbox.pack(fill="both", expand=True, padx=10, pady=10)

        for s in range(6, 73):
            listbox.insert(tk.END, s)

        def select_size():
            selected = listbox.get(tk.ACTIVE)
            if selected:
                self.current_font.config(size=int(selected))
                win.destroy()

        tk.Button(win, text="Apply", command=select_size).pack(pady=5)

    # ---------- STYLE ----------
    def toggle_bold(self):
        weight = self.current_font.actual()["weight"]
        self.current_font.config(weight="normal" if weight=="bold" else "bold")

    def toggle_italic(self):
        slant = self.current_font.actual()["slant"]
        self.current_font.config(slant="roman" if slant=="italic" else "italic")


# ---------- RUN ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = Notepad(root)
    root.mainloop()
