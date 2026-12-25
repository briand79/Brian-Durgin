"""Browse the extracted repository without running its files."""

import codecs
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk


ROOT = Path(__file__).resolve().parents[2]
SUBSYSTEMS = {
    "All files": ".",
    "Sol Lattice": "sol-lattice/sol_ai_lattice-2026-12-20/lattice",
    "Quantum Nine": "sol-lattice/sol_ai_lattice-2026-12-20/q9",
    "Plane Omega Prime": "sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime",
    "Event Horizon": "event-horizon",
    "Bitcoin prototype": "sol-lattice/sol_ai_lattice-2026-12-20/bitcoin",
    "Sol Lattice images": "sol-lattice/sol_ai_lattice-2026-12-20/images",
}
PREVIEW_LIMIT = 256 * 1024


def inside_root(root, path):
    root = root.resolve()
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError("This item points outside the repository.")
    return path


def preview_file(root, path):
    path = inside_root(root, path)
    if not path.is_file():
        raise ValueError("Select a file to preview.")
    with path.open("rb") as source:
        content = source.read(PREVIEW_LIMIT + 1)
    if b"\0" in content:
        return "Binary file. Use Open folder to view it with your usual app."
    try:
        decoder = codecs.getincrementaldecoder("utf-8-sig")()
        text = decoder.decode(content[:PREVIEW_LIMIT], final=len(content) <= PREVIEW_LIMIT)
    except UnicodeDecodeError:
        return "This file cannot be previewed as UTF-8 text. Use Open folder."
    if len(content) > PREVIEW_LIMIT:
        text += "\n\n[Preview limited to the first 256 KiB.]"
    return text


class BrowserWindow:
    def __init__(self, window, root=ROOT):
        self.window = window
        self.root = root.resolve()
        self.current = self.root
        self.entries = []
        window.title("Sol AI Lattice file browser")
        window.geometry("950x650")

        frame = ttk.Frame(window, padding=10)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Browse files and subsystem folders. Files are not run automatically.").pack(anchor="w")
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill="x", pady=8)
        ttk.Label(toolbar, text="Go to:").pack(side="left")
        self.subsystem = ttk.Combobox(toolbar, values=list(SUBSYSTEMS), state="readonly", width=22)
        self.subsystem.set("All files")
        self.subsystem.pack(side="left", padx=5)
        self.subsystem.bind("<<ComboboxSelected>>", self.go_to_subsystem)
        ttk.Button(toolbar, text="Up one folder", command=self.go_up).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Open folder in Windows", command=self.open_folder).pack(side="left", padx=4)
        self.path_label = ttk.Label(frame, text="")
        self.path_label.pack(anchor="w")

        panes = ttk.Panedwindow(frame, orient="horizontal")
        panes.pack(fill="both", expand=True, pady=8)
        listing = ttk.Frame(panes)
        details = ttk.Frame(panes)
        panes.add(listing, weight=1)
        panes.add(details, weight=2)
        ttk.Label(listing, text="Double-click a folder; select a file to preview.").pack(anchor="w")
        list_frame = ttk.Frame(listing)
        list_frame.pack(fill="both", expand=True)
        self.files = tk.Listbox(list_frame, exportselection=False)
        file_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.files.yview)
        self.files.configure(yscrollcommand=file_scroll.set)
        file_scroll.pack(side="right", fill="y")
        self.files.pack(side="left", fill="both", expand=True)
        self.files.bind("<<ListboxSelect>>", self.select_item)
        self.files.bind("<Double-Button-1>", self.open_item)
        ttk.Label(details, text="File preview").pack(anchor="w")
        text_frame = ttk.Frame(details)
        text_frame.pack(fill="both", expand=True)
        self.preview = tk.Text(text_frame, wrap="word", state="disabled")
        text_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=self.preview.yview)
        self.preview.configure(yscrollcommand=text_scroll.set)
        text_scroll.pack(side="right", fill="y")
        self.preview.pack(side="left", fill="both", expand=True)
        self.status = ttk.Label(frame, text="")
        self.status.pack(anchor="w")
        self.show_directory(self.root)

    def set_preview(self, text):
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", text)
        self.preview.configure(state="disabled")

    def show_directory(self, path):
        try:
            path = inside_root(self.root, path)
            entries = sorted(path.iterdir(), key=lambda item: (not item.is_dir(), item.name.casefold()))
        except (OSError, ValueError) as error:
            self.status.config(text=f"Could not open folder: {error}")
            return
        self.current = path
        self.entries = entries
        self.files.delete(0, "end")
        for item in entries:
            self.files.insert("end", ("[Folder] " if item.is_dir() else "[File] ") + item.name)
        self.path_label.config(text=f"Folder: {path.relative_to(self.root) if path != self.root else '.'}")
        self.set_preview("")
        self.status.config(text=f"{len(entries)} items. Files are not executed.")

    def go_to_subsystem(self, _event=None):
        self.show_directory(self.root / SUBSYSTEMS[self.subsystem.get()])

    def go_up(self):
        if self.current != self.root:
            self.show_directory(self.current.parent)

    def selected(self):
        selection = self.files.curselection()
        return self.entries[selection[0]] if selection else None

    def select_item(self, _event=None):
        item = self.selected()
        if item is None:
            return
        try:
            item = inside_root(self.root, item)
            if item.is_dir():
                self.set_preview("Folder: double-click to open.")
            else:
                self.set_preview(preview_file(self.root, item))
            self.status.config(text=f"Selected: {item.name}")
        except (OSError, ValueError) as error:
            self.set_preview(f"Could not preview item: {error}")
            self.status.config(text="Could not preview the selected item.")

    def open_item(self, _event=None):
        item = self.selected()
        if item is not None and item.is_dir():
            self.show_directory(item)

    def open_folder(self):
        try:
            if os.name != "nt":
                raise OSError("Opening folders is available on Windows only.")
            os.startfile(str(inside_root(self.root, self.current)))
        except (OSError, ValueError) as error:
            self.status.config(text=f"Could not open folder in Windows: {error}")


def main():
    window = tk.Tk()
    BrowserWindow(window)
    window.mainloop()


if __name__ == "__main__":
    main()
