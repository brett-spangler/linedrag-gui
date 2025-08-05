# undo_manager.py

import tempfile
import os
import json
import logging

class UndoManager:
    def __init__(self, log_level=logging.INFO):
        self.temp_dir_context = tempfile.TemporaryDirectory()
        self.temp_dir = self.temp_dir_context.name
        self.undo_stack = []
        self.redo_stack = []
        self.logger = logging.getLogger("UndoManager")
        self.logger.setLevel(log_level)

        self.logger.debug(f"Initialized with temp directory: {self.temp_dir}")

    def save_state(self, state, label):
        path = os.path.join(self.temp_dir, f"{label}.json")
        with open(path, "w") as f:
            json.dump(state, f)
        self.logger.debug(f"Saved state '{label}' to: {path}")
        return path

    def load_state(self, path):
        with open(path, "r") as f:
            state = json.load(f)
        self.logger.debug(f"Loaded state from: {path}")
        return state

    def record_state(self, state):
        path = self.save_state(state, f"undo_{len(self.undo_stack)}")
        self.undo_stack.append(path)
        self.redo_stack.clear()
        self.logger.debug(f"Recorded new undo state. Undo stack size: {len(self.undo_stack)} | Redo stack cleared.")

    def undo(self, current_state):
        if len(self.undo_stack) > 1:
            redo_path = self.save_state(current_state, f"redo_{len(self.redo_stack)}")
            self.redo_stack.append(redo_path)

            # Pop current and load previous
            self.undo_stack.pop()  # discard current
            path = self.undo_stack[-1]  # peek at previous
            self.logger.debug(f"Undoing. Loaded from: {path} | Undo stack size: {len(self.undo_stack)} | Redo stack size: {len(self.redo_stack)}")
            self.logger.debug(f"Current state: {current_state}")
            self.logger.debug(f"Undoing to: {self.load_state(path)}")
            return self.load_state(path)
        elif len(self.undo_stack) == 1:
            self.logger.debug("Undo stack only has current state — nothing to undo.")
        else:
            self.logger.warning("Undo stack empty — there current state should be stored but isn't.")
        return current_state

    def redo(self, current_state):
        if self.redo_stack:
            undo_path = self.save_state(current_state, f"undo_{len(self.undo_stack)}")
            self.undo_stack.append(undo_path)
            path = self.redo_stack.pop()
            self.logger.debug(f"Redoing. Loaded from: {path} | Redo stack size: {len(self.redo_stack)} | Undo stack size: {len(self.undo_stack)}")
            return self.load_state(path)
        self.logger.warning("Redo stack empty — nothing to redo.")
        return current_state

    def cleanup(self):
        self.temp_dir_context.cleanup()
        self.logger.debug("Temporary directory cleaned up.")