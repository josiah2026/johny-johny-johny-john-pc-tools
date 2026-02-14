import tkinter as tk
from tkinter import filedialog, font, colorchooser, messagebox
import json

class MiniPowerPoint:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini PowerPoint")

        # Slide data
        self.slides = [{"objects": [], "bg": "white"}]
        self.current = 0
        self.current_font = font.Font(family="Arial", size=28)
        self.current_text_color = "black"

        # Layout
        main = tk.Frame(root)
        main.pack(fill="both", expand=True)

        self.sidebar = tk.Listbox(main, width=25)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.bind("<<ListboxSelect>>", self.select_slide)

        self.canvas = tk.Canvas(main, bg="white")
        self.canvas.pack(side="right", fill="both", expand=True)

        # Drag & selection
        self.drag_data = {"item": None, "x": 0, "y": 0}
        self.selected_item = None

        self.canvas.bind("<ButtonPress-1>", self.on_drag_start)
        self.canvas.bind("<B1-Motion>", self.on_drag_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_drag_end)
        self.root.bind("<Delete>", self.delete_selected)

        # Menu
        self.make_menu()
        self.refresh_sidebar()
        self.render_slide()

    # ---------------- MENU ----------------
    def make_menu(self):
        menubar = tk.Menu(self.root)

        # File
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Save", command=self.save)
        filemenu.add_command(label="Load", command=self.load)
        filemenu.add_separator()
        filemenu.add_command(label="Present", command=self.present)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.root.destroy)

        # Insert
        insert = tk.Menu(menubar, tearoff=0)
        insert.add_command(label="Text Box", command=self.add_text)
        insert.add_command(label="Image", command=self.add_image)

        # Slides
        slide = tk.Menu(menubar, tearoff=0)
        slide.add_command(label="New Slide", command=self.new_slide)
        slide.add_command(label="Delete Slide", command=self.delete_slide)
        slide.add_command(label="Background Color", command=self.change_bg_color)

        # Font
        fontmenu = tk.Menu(menubar, tearoff=0)
        fontmenu.add_command(label="Font", command=self.change_font)
        fontmenu.add_command(label="Size", command=self.change_size)
        fontmenu.add_command(label="Text Color", command=self.change_text_color)

        menubar.add_cascade(label="File", menu=filemenu)
        menubar.add_cascade(label="Insert", menu=insert)
        menubar.add_cascade(label="Slides", menu=slide)
        menubar.add_cascade(label="Font", menu=fontmenu)

        self.root.config(menu=menubar)

    # ---------------- SLIDES ----------------
    def refresh_sidebar(self):
        self.sidebar.delete(0, tk.END)
        for i, _ in enumerate(self.slides):
            self.sidebar.insert(tk.END, f"Slide {i+1}")
        self.sidebar.select_set(self.current)

    def select_slide(self, e):
        if not self.sidebar.curselection(): return
        self.save_objects()
        self.current = self.sidebar.curselection()[0]
        self.render_slide()

    def new_slide(self):
        self.save_objects()
        self.slides.insert(self.current+1, {"objects": [], "bg": "white"})
        self.current += 1
        self.render_slide()

    def delete_slide(self):
        if len(self.slides) > 1:
            del self.slides[self.current]
            self.current = max(0, self.current-1)
            self.render_slide()

    # ---------------- OBJECTS ----------------
    def save_objects(self):
        objs = []
        for item in self.canvas.find_all():
            tags = self.canvas.gettags(item)
            if not tags: continue
            if tags[0] == "text":
                widget = self.canvas.nametowidget(tags[1])
                objs.append({
                    "type": "text",
                    "text": widget.get("1.0", tk.END),
                    "x": self.canvas.coords(item)[0],
                    "y": self.canvas.coords(item)[1],
                    "color": widget.cget("fg")
                })
            if tags[0] == "image":
                objs.append({
                    "type": "image",
                    "path": tags[1],
                    "x": self.canvas.coords(item)[0],
                    "y": self.canvas.coords(item)[1]
                })
        self.slides[self.current]["objects"] = objs

    def render_slide(self):
        bg_color = self.slides[self.current].get("bg", "white")
        self.canvas.delete("all")
        self.canvas.configure(bg=bg_color)

        slide = self.slides[self.current]
        for obj in slide["objects"]:
            if obj["type"] == "text":
                t = tk.Text(
                    self.canvas,
                    font=self.current_font,
                    width=20,
                    height=3,
                    bg="white",
                    fg=obj.get("color", self.current_text_color),
                    relief="flat",
                    highlightthickness=1,
                    highlightbackground="black"
                )
                t.insert("1.0", obj["text"])
                win = self.canvas.create_window(obj["x"], obj["y"], window=t)
                self.canvas.itemconfig(win, tags=("text", str(t)))
                # Right-click to change color individually
                t.bind("<Button-3>", lambda e, widget=t: self.change_individual_text_color(widget))
            if obj["type"] == "image":
                img = tk.PhotoImage(file=obj["path"])
                self.canvas.image = img
                self.canvas.create_image(obj["x"], obj["y"], image=img, tags=("image", obj["path"]))

        self.root.title(f"Slide {self.current+1}")
        self.refresh_sidebar()

    # ---------------- INSERT ----------------
    def add_text(self):
        t = tk.Text(
            self.canvas,
            font=self.current_font,
            width=20,
            height=3,
            bg="white",
            fg=self.current_text_color,
            relief="flat",
            highlightthickness=1,
            highlightbackground="black"
        )
        win = self.canvas.create_window(400, 300, window=t)
        self.canvas.itemconfig(win, tags=("text", str(t)))
        t.bind("<Button-3>", lambda e, widget=t: self.change_individual_text_color(widget))

    def add_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.gif")])
        if not path: return
        img = tk.PhotoImage(file=path)
        self.canvas.image = img
        self.canvas.create_image(400, 300, image=img, tags=("image", path))

    # ---------------- FONT ----------------
    def change_font(self):
        win = tk.Toplevel(self.root)
        listbox = tk.Listbox(win)
        listbox.pack(fill="both", expand=True)
        fonts = list(font.families()); fonts.sort()
        for f in fonts: listbox.insert(tk.END, f)
        def apply():
            self.current_font.config(family=listbox.get(tk.ACTIVE))
            win.destroy()
        tk.Button(win, text="Apply", command=apply).pack()

    def change_size(self):
        win = tk.Toplevel(self.root)
        listbox = tk.Listbox(win)
        listbox.pack(fill="both", expand=True)
        for i in range(8, 73): listbox.insert(tk.END, i)
        def apply():
            self.current_font.config(size=int(listbox.get(tk.ACTIVE)))
            win.destroy()
        tk.Button(win, text="Apply", command=apply).pack()

    def change_text_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.current_text_color = color

    def change_individual_text_color(self, widget):
        color = colorchooser.askcolor()[1]
        if color:
            widget.config(fg=color)

    # ---------------- DRAG ----------------
    def on_drag_start(self, event):
        item = self.canvas.find_closest(event.x, event.y)
        if item:
            self.drag_data = {"item": item[0], "x": event.x, "y": event.y}
            self.selected_item = item[0]

    def on_drag_motion(self, event):
        if self.drag_data["item"]:
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            self.canvas.move(self.drag_data["item"], dx, dy)
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def on_drag_end(self, event):
        self.drag_data["item"] = None

    def delete_selected(self, event):
        if self.selected_item:
            self.canvas.delete(self.selected_item)
            self.selected_item = None

    # ---------------- BACKGROUND COLOR ----------------
    def change_bg_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.slides[self.current]["bg"] = color
            self.render_slide()

    # ---------------- SAVE/LOAD (.amz) ----------------
    def save(self):
        self.save_objects()
        path = filedialog.asksaveasfilename(defaultextension=".amz",
                                            filetypes=[("AMAZE Presentation", "*.amz")])
        if path:
            with open(path, "w") as f:
                json.dump(self.slides, f)

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("AMAZE Presentation", "*.amz")])
        if path:
            with open(path) as f:
                self.slides = json.load(f)
            self.current = 0
            self.render_slide()

    # ---------------- PRESENT ----------------
    def present(self):
        self.save_objects()
        show = tk.Toplevel(self.root)
        show.attributes("-fullscreen", True)
        show.configure(bg="black")
        canvas = tk.Canvas(show, bg="black")
        canvas.pack(fill="both", expand=True)
        index = [0]

        def draw():
            canvas.delete("all")
            slide = self.slides[index[0]]
            bg_color = slide.get("bg", "white")
            canvas.configure(bg=bg_color)
            for obj in slide["objects"]:
                if obj["type"] == "text":
                    canvas.create_text(
                        obj["x"], obj["y"],
                        text=obj["text"],
                        fill=obj.get("color", self.current_text_color),
                        font=("Arial", 48),
                        width=900
                    )
                if obj["type"] == "image":
                    img = tk.PhotoImage(file=obj["path"])
                    canvas.image = img
                    canvas.create_image(obj["x"], obj["y"], image=img)

        def next_slide(e=None):
            if index[0] < len(self.slides)-1:
                index[0] += 1
                draw()

        def prev_slide(e=None):
            if index[0] > 0:
                index[0] -= 1
                draw()

        show.bind("<Right>", next_slide)
        show.bind("<Left>", prev_slide)
        show.bind("<Escape>", lambda e: show.destroy())
        draw()

# ---------- RUN ----------
root = tk.Tk()
MiniPowerPoint(root)
root.mainloop()
