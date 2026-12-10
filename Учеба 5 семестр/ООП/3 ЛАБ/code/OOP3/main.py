
import curses

from adapter import CursesAdapter
from model import TextModel
from view import TextView
from controller import Controller


def main(screen):
    terminal = CursesAdapter(screen)

    model = TextModel()
    view = TextView(terminal)

    controller = Controller(
        model=model,
        view=view,
        terminal=terminal
    )

    controller.run()


if __name__ == "__main__":
    curses.wrapper(main)
