"""Точка входа в игру «Блек Джек»."""

import tkinter as tk
from src.game_gui import BlackjackApp


def main() -> None:
    """Создает главное окно и запускает игру."""
    root = tk.Tk()
    BlackjackApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
