
import curses

from adapter import CursesAdapter
from model import TextModel
from view import TextView
from controller import Controller

from mvc_framework import MVCBuilder


def main(screen):
    terminal = CursesAdapter(screen)

    model = TextModel()
    view = TextView(terminal)
    controller = Controller(model, view)

    app = (
        MVCBuilder()
        .register_model(model)
        .register_view(view)
        .register_controller(controller)
        .register_input_adapter(terminal)
        .build()
    )

    app.run()


if __name__ == "__main__":
    curses.wrapper(main)
