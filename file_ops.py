import os
import tkinter as tk
from tkinter import filedialog

def load_file(listbox, label, file_path, reload=False):
    """Load a file into the listbox and update the label."""
    listbox.delete(0, tk.END)
    if not reload:
        file_path[0] = filedialog.askopenfilename()
    if file_path[0]:
        label.config(text=f"Loaded File: {file_path[0]}")
        with open(file_path[0], 'r') as file:
            lines = file.readlines()
            for line in lines:
                listbox.insert(tk.END, line.strip())
    else:
        file_path[0] = "None"

def save_file(listbox, label, file_path, root):
    """Save the contents of the listbox to a file."""
    split_path = file_path[0].split('.')
    file_ext = split_path[-1]
    split_path_dir = file_path[0].replace("\\", "/").split('/')
    file_dir = '/'.join(split_path_dir[:-1])
    file_name = split_path_dir[-1]

    save_path = filedialog.asksaveasfilename(defaultextension=file_ext, initialdir=file_dir, initialfile=file_name, confirmoverwrite=False)
    if save_path:
        if save_path == file_path[0]:
            split_path = file_path[0].split('.')
            save_path = f"{'.'.join(split_path[:-1])}.0.{split_path[-1]}"

        try_count = 0
        while True:
            try:
                os.rename(file_path[0], save_path)
                with open(file_path[0], 'w') as file:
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
        load_file(listbox, label, file_path, reload=True)