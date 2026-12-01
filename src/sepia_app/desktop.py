"""Tkinter interface for the flowchart module."""

import json
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageColor, ImageDraw, ImageTk

from sepia import Flowchart, KINDS


class BlockDialog(simpledialog.Dialog):
    def __init__(self, parent, block=None):
        self.block = block
        self.values = None
        super().__init__(parent, "Edit block" if block else "Add block")

    def body(self, frame):
        self.configure(background="#20242b")
        frame.configure(background="#20242b", padx=20, pady=16)
        frame.columnconfigure(0, weight=1)
        ttk.Label(
            frame, text="Edit block" if self.block else "Add a block",
            style="DialogTitle.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            frame, text="Give this step a name, shape, and label.",
            style="DialogMuted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 18))

        ttk.Label(frame, text="Block ID", style="Dialog.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.id_entry = ttk.Entry(frame, width=48, style="Dialog.TEntry")
        self.id_entry.grid(row=3, column=0, sticky="ew", pady=(5, 2))
        ttk.Label(
            frame,
            text="A unique name used to connect blocks."
            if not self.block else "The block ID cannot be changed.",
            style="DialogMuted.TLabel",
        ).grid(row=4, column=0, sticky="w", pady=(0, 14))

        ttk.Label(frame, text="Shape", style="Dialog.TLabel").grid(
            row=5, column=0, sticky="w"
        )
        self.kind_names = {kind.replace("_", " ").title(): kind for kind in KINDS}
        self.kind = ttk.Combobox(
            frame, values=tuple(self.kind_names), state="readonly",
            style="Dialog.TCombobox",
        )
        self.kind.grid(row=6, column=0, sticky="ew", pady=(5, 14))
        self.kind.set("Process")

        ttk.Label(frame, text="Block text", style="Dialog.TLabel").grid(
            row=7, column=0, sticky="w"
        )
        self.text = tk.Text(
            frame, width=48, height=5, wrap="word", background="#171a20",
            foreground="#f2ede7", insertbackground="#f2ede7",
            selectbackground="#8c5f46", selectforeground="#ffffff",
            relief="flat", highlightthickness=1, highlightbackground="#3b414b",
            highlightcolor="#c08a65", padx=9, pady=7, font=("Segoe UI", 10),
        )
        self.text.grid(row=8, column=0, sticky="ew", pady=(5, 2))
        ttk.Label(
            frame, text="Shown inside the shape. Unicode and multiple lines are supported.",
            style="DialogMuted.TLabel",
        ).grid(row=9, column=0, sticky="w")
        if self.block:
            self.id_entry.insert(0, self.block.id)
            self.id_entry.configure(state="disabled")
            self.kind.set(self.block.kind.replace("_", " ").title())
            self.text.insert("1.0", self.block.text)
        return self.text if self.block else self.id_entry

    def buttonbox(self):
        buttons = ttk.Frame(self, style="Dialog.TFrame", padding=(25, 0, 25, 20))
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Cancel", command=self.cancel).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            buttons, text="Save changes" if self.block else "Add block",
            command=self.ok, style="Accent.TButton",
        ).pack(side="right")
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)

    def validate(self):
        id = self.id_entry.get().strip()
        text = self.text.get("1.0", "end-1c")
        if not id or not text.strip():
            messagebox.showerror("Missing information", "Enter an ID and block text.", parent=self)
            return False
        self.values = (id, self.kind_names[self.kind.get()], text)
        return True


class ConnectionDialog(simpledialog.Dialog):
    def __init__(self, parent, ids, edge=None):
        self.ids = ids
        self.edge = edge
        self.values = None
        super().__init__(parent, "Edit connection" if edge else "Add connection")

    def body(self, frame):
        ttk.Label(frame, text="From").grid(row=0, column=0, sticky="w")
        self.source = ttk.Combobox(frame, values=self.ids, state="readonly", width=32)
        self.source.grid(row=0, column=1, padx=8, pady=4)
        ttk.Label(frame, text="To").grid(row=1, column=0, sticky="w")
        self.target = ttk.Combobox(frame, values=self.ids, state="readonly", width=32)
        self.target.grid(row=1, column=1, padx=8, pady=4)
        ttk.Label(frame, text="Path label (optional)").grid(row=2, column=0, sticky="w")
        self.label = ttk.Entry(frame, width=35)
        self.label.grid(row=2, column=1, padx=8, pady=4)
        if self.edge:
            self.source.set(self.edge.source)
            self.target.set(self.edge.target)
            self.label.insert(0, self.edge.label)
        elif self.ids:
            self.source.set(self.ids[0])
            self.target.set(self.ids[0])
        return self.source

    def validate(self):
        if self.source.get() not in self.ids or self.target.get() not in self.ids:
            messagebox.showerror("Missing information", "Select both endpoints.", parent=self)
            return False
        self.values = (self.source.get(), self.target.get(), self.label.get())
        return True


def gradient_image(width, height, start, end, radius=18):
    width = max(width, 2)
    height = max(height, 2)
    start_rgb = ImageColor.getrgb(start)
    end_rgb = ImageColor.getrgb(end)
    strip = Image.new("RGB", (256, 1))
    strip.putdata([
        tuple(
            round(start_rgb[channel] + (end_rgb[channel] - start_rgb[channel]) * x / 255)
            for channel in range(3)
        )
        for x in range(256)
    ])
    image = strip.resize((width, height), Image.Resampling.BILINEAR)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width - 1, height - 1), radius=min(radius, width // 2, height // 2), fill=255
    )
    image.putalpha(mask)
    return ImageTk.PhotoImage(image)


class RoundedPanel(tk.Frame):
    def __init__(self, parent, background):
        super().__init__(parent, background=background)
        self.background = background
        self._resize_job = None
        self.canvas = tk.Canvas(self, background=background, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.content = ttk.Frame(self.canvas, style="Card.TFrame", padding=14)
        self._content_item = self.canvas.create_window(
            9, 9, anchor="nw", window=self.content
        )
        self.canvas.bind("<Configure>", self._on_configure)

    def _on_configure(self, event):
        width = max(event.width - 18, 1)
        height = max(event.height - 18, 1)
        self.canvas.itemconfigure(self._content_item, width=width, height=height)
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after_idle(
            lambda w=event.width, h=event.height: self._draw_background(w, h)
        )

    def _draw_background(self, width, height):
        self._resize_job = None
        if not self.winfo_exists():
            return
        self.background_image = gradient_image(
            width, height, "#20242b", "#2a2f37", radius=20
        )
        if not self.canvas.find_withtag("panel-background"):
            self.canvas.create_image(
                0, 0, anchor="nw", image=self.background_image, tags="panel-background"
            )
            self.canvas.tag_lower("panel-background")
        else:
            self.canvas.itemconfigure(
                "panel-background", image=self.background_image
            )


class Editor:
    def __init__(self, root):
        self.root = root
        self.chart = Flowchart()
        self.path = None
        self.saved = self._snapshot()
        root.title("Sepia Flowchart Studio")
        root.geometry("1180x760")
        root.minsize(900, 600)
        root.configure(background="#15171b")
        root.protocol("WM_DELETE_WINDOW", self.close)

        self._configure_style()
        self._build_header()
        self._build_toolbar()

        panels = ttk.Panedwindow(root, orient="horizontal")
        panels.pack(fill="both", expand=True, padx=18, pady=(8, 18))
        left_column = ttk.Frame(panels, style="App.TFrame")
        panels.add(left_column, weight=1)
        self.preview_panel = RoundedPanel(panels, "#15171b")
        panels.add(self.preview_panel, weight=2)

        block_panel = RoundedPanel(left_column, "#15171b")
        block_panel.pack(fill="both", expand=True, pady=(0, 7))
        edge_panel = RoundedPanel(left_column, "#15171b")
        edge_panel.pack(fill="both", expand=True, pady=(7, 0))

        self._build_list_panel(
            block_panel.content, "Blocks", "The steps and decisions in your chart."
        )
        self._build_list_panel(
            edge_panel.content, "Connections", "How each step flows to the next."
        )

        preview_content = self.preview_panel.content
        preview_heading = ttk.Frame(preview_content, style="Card.TFrame")
        preview_heading.pack(fill="x", pady=(0, 10))
        ttk.Label(preview_heading, text="Live preview", style="PanelTitle.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            preview_heading,
            text="Automatically renders here as you edit your flowchart.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(3, 0))
        self.preview_status = ttk.Label(
            preview_content, text="", style="Muted.TLabel", anchor="w"
        )
        self.preview_status.pack(fill="x", pady=(0, 8))
        preview_area = ttk.Frame(preview_content, style="Card.TFrame")
        preview_area.pack(fill="both", expand=True)
        self.live_canvas = tk.Canvas(
            preview_area, background="#111318", highlightthickness=0, bd=0
        )
        self.empty_preview_item = None
        self.live_canvas.bind("<Configure>", self._center_empty_preview)
        vertical = ttk.Scrollbar(
            preview_area, orient="vertical", command=self.live_canvas.yview
        )
        horizontal = ttk.Scrollbar(
            preview_area, orient="horizontal", command=self.live_canvas.xview
        )
        self.live_canvas.configure(
            yscrollcommand=vertical.set, xscrollcommand=horizontal.set
        )
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        self.live_canvas.pack(side="left", fill="both", expand=True)

        self.title_label = ttk.Label(
            root, text="", style="Muted.TLabel", padding=(20, 0, 20, 8)
        )
        self.title_label.pack(anchor="w")
        self.block_list.bind("<Double-Button-1>", lambda event: self.edit_block())
        self.edge_list.bind("<Double-Button-1>", lambda event: self.edit_edge())
        self.refresh()

    def _configure_style(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("App.TFrame", background="#15171b")
        style.configure("Card.TFrame", background="#242830")
        style.configure("Dialog.TFrame", background="#20242b")
        style.configure(
            "Dialog.TLabel", background="#20242b", foreground="#f2ede7",
            font=("Segoe UI Semibold", 10),
        )
        style.configure(
            "DialogTitle.TLabel", background="#20242b", foreground="#fffaf4",
            font=("Segoe UI Semibold", 17),
        )
        style.configure(
            "DialogMuted.TLabel", background="#20242b", foreground="#aeb5c0",
            font=("Segoe UI", 9),
        )
        style.configure(
            "TLabel", background="#15171b", foreground="#f2ede7",
            font=("Segoe UI", 10),
        )
        style.configure(
            "PanelTitle.TLabel", background="#242830", foreground="#fffaf4",
            font=("Segoe UI Semibold", 13),
        )
        style.configure(
            "Muted.TLabel", background="#242830", foreground="#aeb5c0",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Toolbar.TFrame", background="#20242b",
        )
        style.configure(
            "TPanedwindow", background="#15171b",
        )
        style.configure(
            "TEntry", fieldbackground="#171a20", foreground="#f2ede7",
            insertcolor="#f2ede7", bordercolor="#3b414b",
            lightcolor="#3b414b", darkcolor="#3b414b",
        )
        style.configure(
            "TCombobox", fieldbackground="#171a20", foreground="#f2ede7",
            arrowcolor="#cbd1da", bordercolor="#3b414b",
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#171a20")],
            foreground=[("readonly", "#f2ede7")],
        )
        style.configure("Dialog.TEntry", padding=(9, 7))
        style.map(
            "Dialog.TEntry",
            fieldbackground=[("disabled", "#292e36")],
            foreground=[("disabled", "#b8bec7")],
        )
        style.configure("Dialog.TCombobox", padding=(9, 7))
        style.configure(
            "Vertical.TScrollbar", background="#343a44", troughcolor="#171a20",
            bordercolor="#171a20", arrowcolor="#cbd1da",
        )
        style.configure(
            "Horizontal.TScrollbar", background="#343a44", troughcolor="#171a20",
            bordercolor="#171a20", arrowcolor="#cbd1da",
        )
        style.configure(
            "TButton", background="#30353e", foreground="#f2ede7",
            borderwidth=0, focusthickness=0, padding=(11, 7),
            font=("Segoe UI", 9),
        )
        style.map(
            "TButton",
            background=[("active", "#3b424d"), ("pressed", "#49515e")],
            foreground=[("disabled", "#747b86")],
        )
        style.configure(
            "Accent.TButton", background="#9a684c", foreground="#fffaf4",
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#b07858"), ("pressed", "#80553d")],
            foreground=[("active", "#fffaf4")],
        )
        style.configure(
            "Danger.TButton", background="#3b2a2f", foreground="#f0aaa9",
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#503238"), ("pressed", "#60383f")],
        )

    def _build_header(self):
        self.header = tk.Canvas(
            self.root, height=112, background="#15171b", highlightthickness=0, bd=0
        )
        self.header.pack(fill="x", padx=18, pady=(16, 8))
        self.header.bind("<Configure>", self._draw_header)

    def _draw_header(self, event):
        self.header_image = gradient_image(
            event.width, event.height, "#30292d", "#5a3d32", radius=22
        )
        self.header.delete("all")
        self.header.create_image(0, 0, anchor="nw", image=self.header_image)
        self.header.create_text(
            24, 35, anchor="w", text="Sepia Flowchart Studio",
            fill="#fff8ef", font=("Segoe UI Semibold", 20),
        )
        self.header.create_text(
            26, 69, anchor="w", text="Design, connect, and export your ideas.",
            fill="#f2dfcc", font=("Segoe UI", 10),
        )
        self._draw_shape_key(event.width)

    def _draw_shape_key(self, width):
        box_left = max(width - 410, 420)
        box_right = width - 16
        self.header.create_rectangle(
            box_left, 9, box_right, 103,
            fill="#1b1e24", outline="#6f5144", width=1,
        )
        self.header.create_text(
            box_left + 13, 15, anchor="w", text="SHAPE KEY",
            fill="#c9a58d", font=("Segoe UI Semibold", 8),
        )
        for index, kind in enumerate(KINDS):
            column = index // 5
            row = index % 5
            x = box_left + 14 + column * 194
            y = 31 + row * 15
            self._draw_shape_icon(x, y, kind)
            self.header.create_text(
                x + 29, y, anchor="w",
                text=kind.replace("_", " ").title(),
                fill="#ddd4cd", font=("Segoe UI", 8),
            )

    def _draw_shape_icon(self, x, y, kind):
        fill = "#b77c5d"
        outline = "#e0b194"
        left, top, right, bottom = x, y - 5, x + 22, y + 5
        if kind in ("start", "end"):
            self.header.create_oval(
                left, top, left + 11, bottom, fill=fill, outline=outline
            )
            self.header.create_rectangle(
                left + 5, top, right - 5, bottom, fill=fill, outline=fill
            )
            self.header.create_oval(
                right - 11, top, right, bottom, fill=fill, outline=outline
            )
        elif kind == "connector":
            self.header.create_oval(
                left, top, right, bottom, fill=fill, outline=outline
            )
        elif kind == "decision":
            self.header.create_polygon(
                (left + 11, top), (right, y), (left + 11, bottom), (left, y),
                fill=fill, outline=outline,
            )
        elif kind == "input_output":
            self.header.create_polygon(
                (left + 4, top), (right, top), (right - 4, bottom),
                (left, bottom), fill=fill, outline=outline,
            )
        elif kind == "preparation":
            self.header.create_polygon(
                (left + 4, top), (right - 4, top), (right, y),
                (right - 4, bottom), (left + 4, bottom), (left, y),
                fill=fill, outline=outline,
            )
        elif kind == "document":
            self.header.create_polygon(
                (left, top), (right, top), (right, bottom - 2),
                (left + 16, bottom), (left + 11, bottom - 2),
                (left + 6, bottom), (left, bottom - 2),
                fill=fill, outline=outline,
            )
        else:
            self.header.create_rectangle(
                left, top, right, bottom, fill=fill, outline=outline
            )
            if kind == "subprocess":
                for offset in (5, 17):
                    self.header.create_line(
                        left + offset, top, left + offset, bottom, fill="#50392f"
                    )
            elif kind == "database":
                self.header.create_arc(
                    left, top - 2, right, top + 3, start=0, extent=180,
                    style="arc", outline="#50392f",
                )
                self.header.create_arc(
                    left, bottom - 3, right, bottom + 2, start=0, extent=180,
                    style="arc", outline="#50392f",
                )

    def _build_toolbar(self):
        toolbar = ttk.Frame(self.root, style="Toolbar.TFrame", padding=(12, 8))
        toolbar.pack(fill="x", padx=18, pady=(0, 8))
        for label, action, style in (
            ("New", self.new, "TButton"),
            ("Open", self.open, "TButton"),
            ("Save", self.save, "Accent.TButton"),
            ("Save as", self.save_as, "TButton"),
            ("Chart title", self.edit_title, "TButton"),
            ("Colors", self.colors, "TButton"),
            ("Export SVG", lambda: self.export("svg"), "TButton"),
            ("Export PNG", lambda: self.export("png"), "TButton"),
            ("Larger preview", self.preview, "TButton"),
        ):
            ttk.Button(toolbar, text=label, command=action, style=style).pack(
                side="left", padx=3
            )

    def _build_list_panel(self, panel, title, description):
        ttk.Label(panel, text=title, style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Label(panel, text=description, style="Muted.TLabel").pack(
            anchor="w", pady=(3, 10)
        )
        list_frame = ttk.Frame(panel, style="Card.TFrame")
        list_frame.pack(fill="both", expand=True)
        widget = tk.Listbox(
            list_frame,
            exportselection=False,
            background="#171a20",
            foreground="#f2ede7",
            selectbackground="#8c5f46",
            selectforeground="#ffffff",
            highlightthickness=1,
            highlightbackground="#3b414b",
            highlightcolor="#c08a65",
            relief="flat",
            borderwidth=0,
            activestyle="none",
            font=("Segoe UI", 9),
        )
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=widget.yview)
        widget.configure(yscrollcommand=scrollbar.set)
        widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        if title == "Blocks":
            self.block_list = widget
            actions = (
                ("Add block", self.add_block, "Accent.TButton"),
                ("Edit", self.edit_block, "TButton"),
                ("Remove", self.remove_block, "Danger.TButton"),
            )
        else:
            self.edge_list = widget
            actions = (
                ("Add connection", self.add_edge, "Accent.TButton"),
                ("Edit", self.edit_edge, "TButton"),
                ("Remove", self.remove_edge, "Danger.TButton"),
            )
        row = ttk.Frame(panel, style="Card.TFrame")
        row.pack(fill="x", pady=(10, 0))
        for label, action, style in actions:
            ttk.Button(row, text=label, command=action, style=style).pack(
                side="left", padx=(0, 6)
            )

    def _snapshot(self):
        return json.dumps(self.chart.to_dict(), sort_keys=True, ensure_ascii=False)

    def refresh(self):
        self.block_list.delete(0, "end")
        for block in self.chart.blocks:
            self.block_list.insert("end", f"{block.id}  [{block.kind}]  {block.text.replace(chr(10), ' ')}")
        self.edge_list.delete(0, "end")
        for edge in self.chart.connections:
            label = f"  ({edge.label})" if edge.label else ""
            self.edge_list.insert("end", f"{edge.source}  →  {edge.target}{label}")
        name = self.path.name if self.path else "Untitled"
        changed = " *" if self._snapshot() != self.saved else ""
        self.root.title(f"{name}{changed} - Sepia Flowchart Studio")
        self.title_label.configure(
            text=f"Chart title: {self.chart.title or '(none)'}"
        )
        self._update_live_preview()

    def _center_empty_preview(self, event):
        if self.empty_preview_item is not None:
            self.live_canvas.coords(
                self.empty_preview_item, event.width / 2, event.height / 2
            )

    def _update_live_preview(self):
        if not self.chart.blocks:
            self.live_canvas.delete("all")
            self.empty_preview_item = self.live_canvas.create_text(
                self.live_canvas.winfo_width() / 2,
                self.live_canvas.winfo_height() / 2,
                text="Add a block to see your flowchart preview.",
                fill="#9fa6b0", font=("Segoe UI", 11),
            )
            self.live_canvas.configure(
                scrollregion=(
                    0, 0,
                    max(self.live_canvas.winfo_width(), 1),
                    max(self.live_canvas.winfo_height(), 1),
                )
            )
            self.preview_status.configure(text="Ready when you are")
            return
        try:
            image = self.chart.render_preview()
        except (OSError, ValueError, RuntimeError) as exc:
            self.empty_preview_item = None
            self.live_canvas.delete("all")
            self.live_canvas.create_text(
                24, 24, anchor="nw",
                text=f"Preview could not be rendered:\n{exc}",
                fill="#ef9f9c", font=("Segoe UI", 10),
            )
            self.live_canvas.configure(scrollregion=(0, 0, 500, 140))
            self.preview_status.configure(text="Preview unavailable")
            return
        self.preview_image = ImageTk.PhotoImage(image)
        self.empty_preview_item = None
        self.live_canvas.delete("all")
        self.live_canvas.create_image(
            20, 20, anchor="nw", image=self.preview_image
        )
        self.live_canvas.configure(
            scrollregion=(0, 0, image.width + 40, image.height + 40)
        )
        self.preview_status.configure(
            text=f"{len(self.chart.blocks)} blocks  ·  "
            f"{len(self.chart.connections)} connections"
        )

    def edit_title(self):
        title = simpledialog.askstring("Chart title", "Title (leave empty for none):",
                                       initialvalue=self.chart.title, parent=self.root)
        if title is not None:
            self.chart.title = title
            self.refresh()

    @staticmethod
    def selected(widget):
        selection = widget.curselection()
        return selection[0] if selection else None

    def add_block(self):
        dialog = BlockDialog(self.root)
        if dialog.values:
            try:
                self.chart.add_block(*dialog.values)
            except ValueError as exc:
                messagebox.showerror("Cannot add block", str(exc), parent=self.root)
            self.refresh()

    def edit_block(self):
        index = self.selected(self.block_list)
        if index is None:
            messagebox.showinfo("Edit block", "Select a block first.", parent=self.root)
            return
        block = self.chart.blocks[index]
        dialog = BlockDialog(self.root, block)
        if dialog.values:
            _, block.kind, block.text = dialog.values
            self.refresh()

    def remove_block(self):
        index = self.selected(self.block_list)
        if index is None:
            messagebox.showinfo("Remove block", "Select a block first.", parent=self.root)
            return
        block = self.chart.blocks[index]
        if not messagebox.askyesno("Remove block", f"Remove {block.id!r} and its connections?", parent=self.root):
            return
        self.chart.blocks.pop(index)
        self.chart.connections = [
            edge for edge in self.chart.connections
            if edge.source != block.id and edge.target != block.id
        ]
        self.refresh()

    def add_edge(self):
        if not self.chart.blocks:
            messagebox.showinfo("Add connection", "Add blocks first.", parent=self.root)
            return
        dialog = ConnectionDialog(self.root, [block.id for block in self.chart.blocks])
        if dialog.values:
            self.chart.connect(*dialog.values)
            self.refresh()

    def edit_edge(self):
        index = self.selected(self.edge_list)
        if index is None:
            messagebox.showinfo("Edit connection", "Select a connection first.", parent=self.root)
            return
        edge = self.chart.connections[index]
        dialog = ConnectionDialog(self.root, [block.id for block in self.chart.blocks], edge)
        if dialog.values:
            edge.source, edge.target, edge.label = dialog.values
            self.refresh()

    def remove_edge(self):
        index = self.selected(self.edge_list)
        if index is None:
            messagebox.showinfo("Remove connection", "Select a connection first.", parent=self.root)
            return
        self.chart.connections.pop(index)
        self.refresh()

    def colors(self):
        window = tk.Toplevel(self.root)
        window.title("Block colors")
        window.configure(background="#20242b")
        ttk.Label(window, text="Each block type has a left and right gradient color.",
                  padding=10).grid(row=0, column=0, columnspan=3)
        for row, kind in enumerate(KINDS, 1):
            ttk.Label(window, text=kind.replace("_", " ").title(), padding=4).grid(row=row, column=0, sticky="w")
            for column, label in ((0, "Left"), (1, "Right")):
                button = tk.Button(
                    window, text=label, width=12,
                    bg=self.chart.colors[kind][column], fg="#171a20",
                    activeforeground="#171a20", relief="flat",
                )
                button.grid(row=row, column=column + 1, padx=5, pady=2)
                button.configure(command=lambda k=kind, c=column, b=button: self.pick_color(k, c, b))

    def pick_color(self, kind, column, button):
        _, value = colorchooser.askcolor(color=self.chart.colors[kind][column], parent=self.root)
        if value:
            colors = list(self.chart.colors[kind])
            colors[column] = value
            self.chart.set_colors(kind, *colors)
            button.configure(bg=value)
            self.refresh()

    def confirm_discard(self):
        if self._snapshot() == self.saved:
            return True
        answer = messagebox.askyesnocancel("Unsaved changes", "Save changes to this flowchart?", parent=self.root)
        if answer is None:
            return False
        return self.save() if answer else True

    def new(self):
        if self.confirm_discard():
            self.chart = Flowchart()
            self.path = None
            self.saved = self._snapshot()
            self.refresh()

    def open(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(parent=self.root, filetypes=[("Flowchart project", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            chart = Flowchart.load(path)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Cannot open project", str(exc), parent=self.root)
            return
        self.chart = chart
        self.path = Path(path)
        self.saved = self._snapshot()
        self.refresh()

    def save(self):
        if self.path is None:
            return self.save_as()
        try:
            self.chart.save(self.path)
        except OSError as exc:
            messagebox.showerror("Cannot save project", str(exc), parent=self.root)
            return False
        self.saved = self._snapshot()
        self.refresh()
        return True

    def save_as(self):
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".json",
                                            filetypes=[("Flowchart project", "*.json")])
        if not path:
            return False
        old_path = self.path
        self.path = Path(path)
        if not self.save():
            self.path = old_path
            return False
        return True

    def export(self, format):
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=f".{format}",
                                            filetypes=[(f"{format.upper()} image", f"*.{format}")])
        if not path:
            return
        if Path(path).suffix.lower() != f".{format}":
            messagebox.showerror("Cannot export", f"Use a .{format} filename.", parent=self.root)
            return
        try:
            self.chart.export(path)
        except (OSError, ValueError, RuntimeError) as exc:
            messagebox.showerror("Cannot export", str(exc), parent=self.root)
            return
        messagebox.showinfo("Export complete", f"Saved {path}", parent=self.root)

    def preview(self):
        try:
            image = self.chart.render_preview()
        except (OSError, ValueError, RuntimeError) as exc:
            messagebox.showerror("Cannot preview", str(exc), parent=self.root)
            return
        window = tk.Toplevel(self.root)
        window.title("Flowchart preview")
        window.geometry("900x650")
        window.configure(background="#15171b")
        frame = ttk.Frame(window, style="App.TFrame")
        frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(frame, background="#111318", highlightthickness=0, bd=0)
        vertical = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set,
                         scrollregion=(0, 0, image.width, image.height))
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        canvas.pack(side="left", fill="both", expand=True)
        window.preview_image = ImageTk.PhotoImage(image)
        canvas.create_image(0, 0, anchor="nw", image=window.preview_image)

    def close(self):
        if self.confirm_discard():
            self.root.destroy()


def main():
    root = tk.Tk()
    Editor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
