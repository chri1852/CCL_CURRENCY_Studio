"""Shared helpers for Tk widgets."""


def widget_under_pointer(root, event):
    try:
        return root.winfo_containing(event.x_root, event.y_root)
    except KeyError:
        # Tk creates combobox popdowns without a Python widget wrapper.
        return None
