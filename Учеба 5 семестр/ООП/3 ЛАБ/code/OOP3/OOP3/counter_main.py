
import curses

from adapter import CursesAdapter

from mvc_framework import MVCBuilder

from counter_model import CounterModel
from counter_view import CounterView
from counter_controller import CounterController


def main(screen):
    terminal = CursesAdapter(screen)

    model = CounterModel()
    view = CounterView(terminal)
    controller = CounterController(model)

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
