import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from dragdrop_listbox import DragDropListbox
from file_ops import load_file, save_file
from undo_manager import UndoManager
import logging

class FileArrangerApp:
	def __init__(self, root, log_level):
		logging.basicConfig(
			level=log_level,
			format='[FileArrangerApp] %(levelname)s: %(message)s'
		)
		self.root = root
		self.root.geometry("800x500")
		self.root.title("File Arranger")
		self.file_path = ["None"]
		self.dark_mode_enabled = False

		self.undo_manager = UndoManager(log_level=logging.DEBUG)

		self.create_menubar()
		self.setup_widgets()

	def _Toplevel(self, *args, **kwargs):
		"""Overrides the default Toplevel to ensure dark mode respects the FileArrangerApp."""
		window = tk.Toplevel(*args, **kwargs)
		# check if FileArrangerApp has dark mode enabled
		if self.dark_mode_enabled:
			# if so, create a Toplevel with dark mode enabled
			self.enable_dark_mode(window)

		return window

	def create_menubar(self):
		"""Create the menubar with file operations and help options."""
		menubar = tk.Menu(self.root)

		# File menu
		file_menu = tk.Menu(menubar, tearoff=0)
		file_menu.add_command(label="Load File", command=self.load_file, accelerator="Ctrl+O")
		file_menu.add_command(label="Save File", command=self.save_file, accelerator="Ctrl+S")
		file_menu.add_separator()
		file_menu.add_command(label="Exit", command=self.root.quit)
		menubar.add_cascade(label="File", menu=file_menu)
		self.root.bind("<Control-o>", lambda e: self.load_file())
		self.root.bind("<Control-s>", lambda e: self.save_file())

		# Edit menu
		edit_menu = tk.Menu(menubar, tearoff=0)
		edit_menu.add_command(label="Undo", command=self.perform_undo, accelerator="Ctrl+Z")
		edit_menu.add_command(label="Redo", command=self.perform_redo, accelerator="Ctrl+Y")
		menubar.add_cascade(label="Edit", menu=edit_menu)
		self.root.bind("<Control-z>", lambda e: self.perform_undo())
		self.root.bind("<Control-y>", lambda e: self.perform_redo())

		# Help menu
		help_menu = tk.Menu(menubar, tearoff=0)
		help_menu.add_command(label="How This Works", command=self.show_help)
		menubar.add_cascade(label="Help", menu=help_menu)

		# View menu
		view_menu = tk.Menu(menubar, tearoff=0)
		view_menu.add_command(label="View Full Text", command=self.view_full_text)
		view_menu.add_command(label="Toggle Dark Mode", command=self.toggle_dark_mode)
		menubar.add_cascade(label="View", menu=view_menu)

		self.root.config(menu=menubar)
		
	def show_help(self):
		help_text = (
			"📁 Load File: Opens a text file into the listbox.\n"
			"💾 Save File: Writes the current listbox contents to disk.\n"
			"🔼🔽 Move Up/Down: Reorder lines manually.\n"
			"🗑️ Delete Line: Removes a line from the active list.\n"
			"↩️ Restore Line: Returns a deleted line to the list.\n"
			"👀 View Full Text: Opens a scrollable window with complete contents.\n"
			"\nShortcuts:\nCtrl+O - Load File\nCtrl+S - Save File"
		)
		tk.messagebox.showinfo("Help - File Arranger", help_text)

	def view_full_text(self):
		"""Open a new window to display the full text of the listbox."""
		full_window = self._Toplevel(self.root)
		full_window.title("Full Text View")
		full_window.geometry("600x400")
		full_window.configure(bg="#2e2e2e")

		text_display = tk.Text(full_window, wrap=tk.WORD)
		text_display.pack(fill=tk.BOTH, expand=True)

		if self.dark_mode_enabled:
			self.enable_dark_mode(full_window)

		# Populate text widget
		for i in range(self.listbox.size()):
			text_display.insert(tk.END, self.listbox.get(i) + "\n")

	def enable_dark_mode(self, target_window):
		"""Enable dark mode styles for the application."""
		dark_bg = "#2e2e2e"
		light_fg = "#ffffff"

		target_window.configure(bg=dark_bg)

		# Recursively update child widgets
		for widget in target_window.winfo_children():
			widget_type = widget.winfo_class()

			if widget_type in ("Label", "Button", "Listbox", "Text"):
				widget.configure(bg=dark_bg, fg=light_fg)

			if widget_type == "Text":
				widget.configure(
					insertbackground=light_fg,
					selectbackground="#444444",
					selectforeground=light_fg
				)

			if widget_type == "Listbox":
				widget.configure(
					selectbackground="#444444",
					selectforeground=light_fg,
					highlightbackground="#555555"
				)

			if widget_type == "Button":
				widget.configure(
					activebackground="#555555",
					activeforeground=light_fg,
					relief=tk.FLAT
				)

	def disable_dark_mode(self, target_window):
		"""Disable dark mode and revert to light mode styles."""
		light_bg = "#f0f0f0"
		dark_fg = "#000000"

		target_window.configure(bg=light_bg)

		# Recursively update child widgets
		for widget in target_window.winfo_children():
			widget_type = widget.winfo_class()

			if widget_type in ("Label", "Button", "Listbox", "Text"):
				widget.configure(bg=light_bg, fg=dark_fg)

			if widget_type == "Text":
				widget.configure(
					insertbackground=dark_fg,
					selectbackground="#d0d0d0",
					selectforeground=dark_fg
				)

			if widget_type == "Listbox":
				widget.configure(
					selectbackground="#d0d0d0",
					selectforeground=dark_fg,
					highlightbackground="#cccccc"
				)

			if widget_type == "Button":
				widget.configure(
					activebackground="#cccccc",
					activeforeground=dark_fg,
					relief=tk.RAISED
				)

	def toggle_dark_mode(self):
		"""Toggle dark mode for the application."""
		self.dark_mode_enabled = not getattr(self, "dark_mode_enabled", False)
		if self.dark_mode_enabled:
			self.enable_dark_mode(self.root)
		else:
			self.disable_dark_mode(self.root)  # You'd define this with the original styles

		# check for other windows that might need dark mode toggling
		for window in self.root.winfo_children():
			if isinstance(window, tk.Toplevel):
				if self.dark_mode_enabled:
					self.enable_dark_mode(window)
				else:
					self.disable_dark_mode(window)

	def setup_widgets(self):
		"""Set up the main application widgets."""
		self.listbox = DragDropListbox(self.root)
		self.listbox.pack(fill=tk.BOTH, expand=True)
		self.listbox.bind("<<ListboxReordered>>", lambda e: self.record_state())

		self.move_up_button = tk.Button(self.root, text="Move Up", command=self.listbox.move_up)
		self.move_up_button.pack(side=tk.LEFT, padx=10, pady=10)

		self.move_down_button = tk.Button(self.root, text="Move Down", command=self.listbox.move_down)
		self.move_down_button.pack(side=tk.LEFT, padx=10, pady=10)

		self.delete_button = tk.Button(self.root, text="Delete Line", command=self.delete_line)
		self.delete_button.pack(side=tk.LEFT, padx=10, pady=10)

		self.restore_button = tk.Button(self.root, text="Restore Line", command=self.restore_line)
		self.restore_button.pack(side=tk.LEFT, padx=10, pady=10)

		self.label = tk.Label(self.root, text=f"Loaded File: {self.file_path[0]}")
		self.label.config(wraplength=200, anchor="e")
		self.label.pack(pady=10)

		self.deleted_listbox = tk.Listbox(self.root)
		self.deleted_listbox.pack(fill=tk.BOTH, expand=True)

		self.deleted_label = tk.Label(self.root, text="Deleted Lines")
		self.deleted_label.pack(pady=10)

	def delete_line(self):
		self.undo_manager.record_state(self.get_current_state())
		selected_index = self.listbox.curselection()
		if selected_index:
			deleted_line = self.listbox.get(selected_index)
			self.deleted_listbox.insert(tk.END, deleted_line)
			self.listbox.delete(selected_index)

	def restore_line(self):
		self.undo_manager.record_state(self.get_current_state())
		selected_index = self.deleted_listbox.curselection()
		if selected_index:
			restored_line = self.deleted_listbox.get(selected_index)
			self.listbox.insert(tk.END, restored_line)
			self.deleted_listbox.delete(selected_index)

	def load_file(self):
		load_file(self.listbox, self.label, self.file_path)
		self.record_state()

	def save_file(self):
		save_file(self.listbox, self.label, self.file_path, self.root)
	
	def get_current_state(self):
		return {
			"main": [self.listbox.get(i) for i in range(self.listbox.size())],
			"deleted": [self.deleted_listbox.get(i) for i in range(self.deleted_listbox.size())]
		}
	
	def record_state(self):
		self.undo_manager.record_state(self.get_current_state())

	def set_state(self, state):
		"""Set the listbox and deleted listbox to a specific state."""
		self.listbox.delete(0, tk.END)
		for line in state.get("main", []):
			self.listbox.insert(tk.END, line)

		self.deleted_listbox.delete(0, tk.END)
		for line in state.get("deleted", []):
			self.deleted_listbox.insert(tk.END, line)
	
	def perform_undo(self):
		state = self.undo_manager.undo(self.get_current_state())
		self.set_state(state)

	def perform_redo(self):
		state = self.undo_manager.redo(self.get_current_state())
		self.set_state(state)

if __name__ == "__main__":
	root = tk.Tk()
	app = FileArrangerApp(root, log_level=logging.DEBUG)
	root.mainloop()