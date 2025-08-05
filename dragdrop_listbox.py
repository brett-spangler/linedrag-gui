import tkinter as tk

class DragDropListbox(tk.Listbox):
    """A Tkinter listbox with drag'n'drop reordering of entries."""
    def __init__(self, master, **kw):
        """Initialize the listbox with single selection mode."""
        kw['selectmode'] = tk.SINGLE
        super().__init__(master, kw)
        self.bind('<Button-1>', self.set_current)
        self.bind('<B1-Motion>', self.shift_selection)
        self.bind('<ButtonRelease-1>', self.on_drop)
        self.curIndex = None

    def set_current(self, event):
        """Set the current index based on mouse click."""
        self.curIndex = self.nearest(event.y)

    def trigger_reordered_event(self):
        """Trigger a custom event when the listbox is reordered."""
        self.event_generate("<<ListboxReordered>>")

    def on_drop(self, event):
        """Fire event only after drop is complete."""
        self.trigger_reordered_event()

    def shift_selection(self, event):
        """Shift the selection based on mouse movement."""
        i = self.nearest(event.y)
        if i < self.curIndex:
            x = self.get(i)
            self.delete(i)
            self.insert(i+1, x)
            self.curIndex = i
        elif i > self.curIndex:
            x = self.get(i)
            self.delete(i)
            self.insert(i-1, x)
            self.curIndex = i

    def move_up(self):
        """Move the selected item up in the listbox."""
        selected_index = self.curselection()
        if selected_index:
            selected_index = selected_index[0]
            if selected_index > 0:
                item = self.get(selected_index)
                self.delete(selected_index)
                self.insert(selected_index - 1, item)
                self.selection_set(selected_index - 1)
        self.trigger_reordered_event()

    def move_down(self):
        """Move the selected item down in the listbox."""
        selected_index = self.curselection()
        if selected_index:
            selected_index = selected_index[0]
            if selected_index < self.size() - 1:
                item = self.get(selected_index)
                self.delete(selected_index)
                self.insert(selected_index + 1, item)
                self.selection_set(selected_index + 1)
        self.trigger_reordered_event()