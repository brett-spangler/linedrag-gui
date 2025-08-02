import os
import tkinter as tk
from tkinter import filedialog
file_path = "None"

class DragDropListbox(tk.Listbox):
    """ A Tkinter listbox with drag'n'drop reordering of entries. """
    def __init__(self, master, **kw):
        kw['selectmode'] = tk.SINGLE
        tk.Listbox.__init__(self, master, kw)
        self.bind('<Button-1>', self.setCurrent)
        self.bind('<B1-Motion>', self.shiftSelection)
        self.curIndex = None

    def setCurrent(self, event):
        self.curIndex = self.nearest(event.y)

    def shiftSelection(self, event):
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
        selected_index = self.curselection()
        if selected_index:
            selected_index = selected_index[0]
            if selected_index > 0:
                item = self.get(selected_index)
                self.delete(selected_index)
                self.insert(selected_index - 1, item)
                self.selection_set(selected_index - 1)

    def move_down(self):
        selected_index = self.curselection()
        if selected_index:
            selected_index = selected_index[0]
            if selected_index < self.size() - 1:
                item = self.get(selected_index)
                self.delete(selected_index)
                self.insert(selected_index + 1, item)
                self.selection_set(selected_index + 1)
    

def load_file(reload=False):
    global file_path
    listbox.delete(0, tk.END)
    if not reload:
        file_path = filedialog.askopenfilename()
    if file_path:
        label.config(text=f"Loaded File: {file_path}")
        with open(file_path, 'r') as file:
            lines = file.readlines()
            for line in lines:
                listbox.insert(tk.END, line.strip())
    else:
        file_path = "None"

def save_file():
    split_path = file_path.split('.')
    file_ext = split_path[-1]
    split_path = file_path.split('/')
    file_dir = ''.join(split_path[:-2])
    file_name = split_path[-1]
    
    save_path = filedialog.asksaveasfilename(defaultextension=file_ext, initialdir=file_dir, initialfile=file_name, confirmoverwrite=False)
    if save_path:
        if save_path == file_path:
            split_path = file_path.split('.')
            save_path = f"{''.join(split_path[:-1])}.0.{split_path[-1]}"

        try_count = 0
        while True:
            try:
                os.rename(file_path, save_path)
                with open(file_path, 'w') as file:
                    lines = listbox.get(0, tk.END)
                    file.write('\n'.join(lines))
                break
            except Exception as e:
                print(e)
                try_count += 1
                split_path = save_path.split('.')
                save_path = f"{'.'.join(split_path[:-2])}.{try_count}.{split_path[-1]}"
                if try_count > 98:
                    shame_label = tk.Label(root, text="Wow, that's a lot of backups.")
                    shame_label.pack()
                elif try_count > 500:
                    print('Sorry')
                    exit()
        load_file(reload=True)

def delete_line():
    selected_index = listbox.curselection()
    if selected_index:
        deleted_line = listbox.get(selected_index)
        deleted_listbox.insert(tk.END, deleted_line)
        listbox.delete(selected_index)

def restore_line():
    selected_index = deleted_listbox.curselection()
    if selected_index:
        restored_line = deleted_listbox.get(selected_index)
        listbox.insert(tk.END, restored_line)
        deleted_listbox.delete(selected_index)

root = tk.Tk()
root.geometry("800x500")
root.title("File Arranger")

listbox = DragDropListbox(root)
listbox.pack(fill=tk.BOTH, expand=True)

load_button = tk.Button(root, text="Load File", command=load_file)
load_button.pack(side=tk.LEFT, padx=10, pady=10)

save_button = tk.Button(root, text="Save File", command=save_file)
save_button.pack(side=tk.LEFT, padx=10, pady=10)

move_up_button = tk.Button(root, text="Move Up", command=listbox.move_up)
move_up_button.pack(side=tk.LEFT, padx=10, pady=10)

move_down_button = tk.Button(root, text="Move Down", command=listbox.move_down)
move_down_button.pack(side=tk.LEFT, padx=10, pady=10)

delete_button = tk.Button(root, text="Delete Line", command=delete_line)
delete_button.pack(side=tk.LEFT, padx=10, pady=10)

restore_button = tk.Button(root, text="Restore Line", command=restore_line)
restore_button.pack(side=tk.LEFT, padx=10, pady=10)

# Create the label for displaying the loaded file name
label = tk.Label(root, text=f"Loaded File: {file_path}")
label.config(wraplength=200, anchor="e")
label.pack(pady=10)

# Create the listbox for deleted lines
deleted_listbox = tk.Listbox(root)
deleted_listbox.pack(fill=tk.BOTH, expand=True)
deleted_label = tk.Label(root, text="Deleted Lines")
deleted_label.pack(pady=10)

# Run the main loop
root.mainloop()
