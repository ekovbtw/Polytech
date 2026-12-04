import random
from timeit import default_timer as timer
import pygame

class WordCategory:
    def __init__(self, name: str, words: list[str]) -> None:
        self._name = name
        self._words = words.copy()

    def get_name(self) -> str:
        return self._name

    def random_word(self) -> str:
        return random.choice(self._words)


class GameSession:
    def __init__(self, category: WordCategory) -> None:
        self._word: str = category.random_word()

        self._correct_letters: set[str] = set()
        self._wrong_letters: list[str] = []

        self._remaining_unique_letters: int = len(set(self._word) - {" "})
        self._max_errors: int = 20

        self._start_time: float = timer()
        self._category_name = category.get_name()


    def guess(self, letter: str) -> bool:
        letter = letter.lower()

        if len(letter) != 1 or not letter.isalpha():
            return False

        if letter in self._word:
            if letter not in self._correct_letters:
                self._correct_letters.add(letter)
                self._remaining_unique_letters -= 1

            return True

        if letter not in self._wrong_letters:
            self._wrong_letters.append(letter)
        return False

    def masked_word(self) -> str:
        result: list[str] = []

        for char in self._word:
            if char == " ":
                result.append(" ")
            elif char in self._correct_letters:
                result.append(char)
            else:
                result.append("_")

        return "".join(result)
    
    def error_count(self) -> int:
        return len(self._wrong_letters)

    def is_won(self) -> bool:
        return self._remaining_unique_letters == 0

    def is_lost(self) -> bool:
        return self.error_count() >= self._max_errors

    def wrong_letters(self) -> list[str]:
        return self._wrong_letters.copy()


    def remaining_attempts(self) -> int:
        return self._max_errors - self.error_count()


    def category_name(self) -> str:
        return self._category_name

    def elapsed_time(self) -> float:
        return timer() - self._start_time


class Button:
    def __init__(
        self,
        text: str,
        action: str,
        rect: pygame.Rect,
        normal_color: tuple[int, int, int],
        hover_color: tuple[int, int, int],
        text_color: tuple[int, int, int]
    ) -> None:
        self._text = text
        self._action = action
        self._rect = rect

        self._normal_color = normal_color
        self._hover_color = hover_color
        self._text_color = text_color

        self._font = pygame.font.Font(None, 20)

    def draw(self, screen: pygame.Surface) -> None:
        mouse_pos = pygame.mouse.get_pos()

        if self._rect.collidepoint(mouse_pos):
            color = self._hover_color
        else:
            color = self._normal_color

        pygame.draw.rect(screen, color, self._rect)

        text_surface = self._font.render(
            self._text, True, self._text_color
        )

        text_rect = text_surface.get_rect(
            center=self._rect.center
        )

        screen.blit(text_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self._rect.collidepoint(event.pos)
        ):
            return self._action

        return None


class Menu:
    def __init__(self, categories: list[WordCategory]) -> None:
        self._categories = categories.copy()

        self._main_buttons: list[Button] = []
        self._pause_buttons: list[Button] = []
        self._result_buttons: list[Button] = []
        self._title_font = pygame.font.Font(None, 48)
        self._info_font = pygame.font.Font(None, 32)

        # Кнопки выбора категорий
        positions = [
            (150, 450),
            (550, 450),
            (150, 50),
            (550, 50)
        ]

        for category, (x, y) in zip(self._categories, positions):
            button = Button(
                category.get_name(),
                category.get_name(),
                pygame.Rect(x, y, 150, 100),
                (0, 0, 0),
                (192, 192, 192),
                (255, 255, 255)
            )
            self._main_buttons.append(button)

        # Кнопки паузы
        self._pause_buttons = [
            Button(
                "Continue", "resume",
                pygame.Rect(150, 450, 100, 50),
                (255, 97, 81), (255, 165, 145),
                (255, 255, 255)
            ),
            Button(
                "Quit", "quit",
                pygame.Rect(550, 450, 100, 50),
                (42, 129, 255), (126, 178, 255),
                (255, 255, 255)
            )
        ]

        # Кнопки результата
        self._result_buttons = [
            Button(
                "Yes", "quit",
                pygame.Rect(350, 420, 100, 50),
                (255, 97, 81), (255, 165, 145),
                (255, 255, 255)
            ),
            Button(
                "No", "main_menu",
                pygame.Rect(350, 500, 100, 50),
                (255, 97, 81), (255, 165, 145),
                (255, 255, 255)
            )
        ]
    def draw_main_menu(self, screen: pygame.Surface) -> None:
        screen.fill((255, 255, 255))

        title = self._title_font.render(
            "Choose a category", True, (0, 0, 0)
        )

        title_rect = title.get_rect(
            center=(screen.get_width() // 2,
                    screen.get_height() // 2)
        )

        screen.blit(title, title_rect)

        for button in self._main_buttons:
            button.draw(screen)
   
    def draw_pause_menu(self, screen: pygame.Surface) -> None:
        screen.fill((255, 255, 255))

        title = self._title_font.render(
            "Paused", True, (0, 0, 0)
        )

        title_rect = title.get_rect(
            center=(screen.get_width() // 2,
                    screen.get_height() // 2)
        )

        screen.blit(title, title_rect)

        for button in self._pause_buttons:
            button.draw(screen)

    def draw_result_menu(
        self,
        screen: pygame.Surface,
        session: GameSession
    ) -> None:
        screen.fill((255, 255, 255))

        if session.is_won():
            message = "You won!"
        elif session.is_lost():
            message = "You lost!"
        else:
            message = "Game finished"

        title = self._title_font.render(
            message, True, (255, 97, 81)
        )

        title_rect = title.get_rect(
            center=(screen.get_width() // 2, 180)
        )

        screen.blit(title, title_rect)

        time_text = self._info_font.render(
            f"Time taken: {round(session.elapsed_time())}s",
            True,
            (255, 97, 81)
        )

        time_rect = time_text.get_rect(
            center=(screen.get_width() // 2, 260)
        )

        screen.blit(time_text, time_rect)

        for button in self._result_buttons:
            button.draw(screen)

    def handle_main_event(
        self,
        event: pygame.event.Event
    ) -> WordCategory | None:

        for category, button in zip(
            self._categories, self._main_buttons
        ):
            action = button.handle_event(event)

            if action == category.get_name():
                return category

        return None

    def handle_pause_event(
        self,
        event: pygame.event.Event
    ) -> str | None:

        for button in self._pause_buttons:
            action = button.handle_event(event)

            if action is not None:
                return action

        return None

    def handle_result_event(
        self,
        event: pygame.event.Event
    ) -> str | None:

        for button in self._result_buttons:
            action = button.handle_event(event)

            if action is not None:
                return action

        return None

class HangmanRenderer:
    def __init__(self) -> None:
        self._font_small = pygame.font.Font(None, 20)
        self._font_medium = pygame.font.Font(None, 32)
        self._font_large = pygame.font.Font(None, 40)

        self._colors = {
            "black": (0, 0, 0),
            "white": (255, 255, 255),
            "red": (255, 97, 81)
        }

    def render(
        self,
        screen: pygame.Surface,
        session: GameSession
    ) -> None:

        screen.fill(self._colors["white"])

        self.draw_word(screen, session)
        self.draw_hangman(screen, session.error_count())
        self.draw_wrong_letters(screen, session.wrong_letters())
        self.draw_attempts(screen, session.remaining_attempts())

        title = self._font_large.render(
            session.category_name(),
            True,
            self._colors["black"]
        )

        title_rect = title.get_rect(
            center=(screen.get_width() // 2, 50)
        )

        screen.blit(title, title_rect)

    def draw_word(
        self,
        screen: pygame.Surface,
        session: GameSession
    ) -> None:

        word = "   ".join(
        " ".join(part)
        for part in session.masked_word().split(" ")
        )   

        text = self._font_large.render(
            word,
            True,
            self._colors["black"]
        )

        text_rect = text.get_rect(
            center=(screen.get_width() // 2, 200)
        )

        screen.blit(text, text_rect)

    def draw_hangman(
        self,
        screen: pygame.Surface,
        errors: int
    ) -> None:

        color = self._colors["black"]

        if errors >= 1:
            pygame.draw.rect(screen, color, (450, 550, 100, 10))
        if errors >= 2:
            pygame.draw.rect(screen, color, (550, 550, 100, 10))
        if errors >= 3:
            pygame.draw.rect(screen, color, (650, 550, 100, 10))
        if errors >= 4:
            pygame.draw.rect(screen, color, (500, 450, 10, 100))
        if errors >= 5:
            pygame.draw.rect(screen, color, (500, 350, 10, 100))
        if errors >= 6:
            pygame.draw.rect(screen, color, (500, 250, 10, 100))
        if errors >= 7:
            pygame.draw.rect(screen, color, (500, 250, 150, 10))
        if errors >= 8:
            pygame.draw.rect(screen, color, (600, 250, 100, 10))
        if errors >= 9:
            pygame.draw.rect(screen, color, (600, 250, 10, 50))
        if errors >= 10:
            pygame.draw.line(screen, color, (505, 505), (550, 550), 10)
        if errors >= 11:
            pygame.draw.line(screen, color, (550, 250), (505, 295), 10)
        if errors >= 12:
            pygame.draw.line(screen, color, (505, 505), (460, 550), 10)
        if errors >= 13:
            pygame.draw.circle(screen, color, (605, 325), 30)
        if errors >= 14:
            pygame.draw.rect(screen, color, (600, 350, 10, 60))
        if errors >= 15:
            pygame.draw.rect(screen, color, (600, 410, 10, 60))
        if errors >= 16:
            pygame.draw.line(screen, color, (605, 375), (550, 395), 10)
        if errors >= 17:
            pygame.draw.line(screen, color, (605, 375), (650, 395), 10)
        if errors >= 18:
            pygame.draw.line(screen, color, (605, 465), (550, 485), 10)
        if errors >= 19:
            pygame.draw.line(screen, color, (605, 465), (650, 485), 10)

    def draw_wrong_letters(
        self,
        screen: pygame.Surface,
        letters: list[str]
    ) -> None:

        color = self._colors["black"]

        pygame.draw.rect(
            screen,
            color,
            (100, 300, 250, 250),
            2
        )

        for index, letter in enumerate(letters):
            row = index // 5
            column = index % 5

            text = self._font_large.render(
                letter, True, color
            )

            text_rect = text.get_rect(
                center=(
                    110 + column * 40,
                    350 + row * 50
                )
            )

            screen.blit(text, text_rect)

    def draw_attempts(
        self,
        screen: pygame.Surface,
        attempts: int
    ) -> None:

        text = self._font_small.render(
            f"Chances: {attempts}",
            True,
            self._colors["black"]
        )

        text_rect = text.get_rect(
            topright=(700, 20)
        )

        screen.blit(text, text_rect)

class Game:
    def __init__(self) -> None:
        pygame.init()

        # Основные параметры приложения
        self._screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Hangman!")

        self._clock = pygame.time.Clock()
        self._running = True
        self._state = "menu"

        # Категории слов
        categories = [
            WordCategory("Animals", [
                "cow", "dog", "cat", "pig", "zebra",
                "bird", "giraffe", "lion", "tiger",
                "penguin", "hamster", "fox", "panda",
                "bear", "cheetah", "ostrich", "meerkat",
                "whale", "shark", "horse", "monkey",
                "octopus", "kitten", "kangaroo",
                "chicken", "fish", "rabbit", "sheep"
            ]),

            WordCategory("Vehicles", [
                "car", "bus", "train", "airplane",
                "plane", "ship", "jet", "boat", "lorry",
                "tractor", "bike", "motorbike", "tram",
                "van", "ambulance", "fire engine",
                "rocket", "taxi", "caravan", "coach",
                "lorry", "scooter", "sleigh", "tank",
                "wagon", "spaceship"
            ]),

            WordCategory("Foods", [
                "apple", "banana", "orange", "peach",
                "pizza", "donut", "chips", "sandwich",
                "cookie", "cucumber", "carrot",
                "sweetcorn", "ice cream", "pancake",
                "bread", "potato", "tomato", "nuts",
                "yogurt", "pasta", "rice", "cheese",
                "soup", "fish", "egg", "meat", "ham",
                "sausage"
            ]),

            WordCategory("Sports", [
                "rugby", "football", "netball",
                "basketball", "swimming", "hockey",
                "curling", "running", "golf", "tennis",
                "badmington", "archery", "volleyball",
                "bowling", "dancing", "gym", "skating",
                "baseball", "rounders", "boxing",
                "climbing", "canoe", "cycling",
                "fencing", "karate", "shooting",
                "cricket"
            ])
        ]

        # Создание компонентов приложения
        self._menu = Menu(categories)
        self._renderer = HangmanRenderer()
        self._session: GameSession | None = None

    def run(self) -> None:
        while self._running:

            for event in pygame.event.get():
                self._handle_event(event)

            if not self._running:
                break

            self._draw()

            pygame.display.flip()
            self._clock.tick(60)

        pygame.quit()

    def _draw(self) -> None:

        if self._state == "menu":
            self._menu.draw_main_menu(self._screen)

        elif self._state == "playing":
            if self._session is not None:
                self._renderer.render(
                    self._screen,
                    self._session
                )

        elif self._state == "paused":
            self._menu.draw_pause_menu(self._screen)

        elif self._state == "result":
            if self._session is not None:
                self._menu.draw_result_menu(
                    self._screen,
                    self._session
                )

    def _start_round(self, category: WordCategory) -> None:
        self._session = GameSession(category)
        self._state = "playing"

    def _handle_event(self, event: pygame.event.Event) -> None:

        # Закрытие приложения
        if event.type == pygame.QUIT:
            self._running = False
            return

        # Главное меню
        if self._state == "menu":
            category = self._menu.handle_main_event(event)

            if category is not None:
                self._start_round(category)

            return

        # Игровой процесс
        if self._state == "playing":

            if event.type != pygame.KEYDOWN:
                return

            # Пауза
            if event.key == pygame.K_SPACE:
                self._state = "paused"

            # Возврат в главное меню
            elif event.key == pygame.K_ESCAPE:
                self._session = None
                self._state = "menu"

            # Ввод букв
            elif pygame.K_a <= event.key <= pygame.K_z:
                if self._session is not None:
                    letter = chr(event.key)
                    self._session.guess(letter)

                    if (
                        self._session.is_won()
                        or self._session.is_lost()
                    ):
                        self._state = "result"

            return

        # Экран паузы
        if self._state == "paused":
            action = self._menu.handle_pause_event(event)

            if action == "resume":
                self._state = "playing"

            elif action == "quit":
                self._running = False

            return

        # Экран результата
        if self._state == "result":
            action = self._menu.handle_result_event(event)

            if action == "quit":
                self._running = False

            elif action == "main_menu":
                self._session = None
                self._state = "menu"


if __name__ == "__main__":
    game = Game()
    game.run()
