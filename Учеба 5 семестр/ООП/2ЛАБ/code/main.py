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

        self._remaining_unique_letters: int = len(set(self._word))
        self._max_errors: int = 20

        self._start_time: float = timer()


    def guess(self, letter: str) -> bool:
        letter = letter.lower()

        if len(letter) != 1 or not letter.isalpha():
            return False

        if letter in self._word:
            if letter not in self._correct_letters:
                self._correct_letters.add(letter)
                self._remaining_unique_letters -= 1

            return True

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

    