import unittest
import pygame
from main import WordCategory, GameSession, Button
import main
print("Используется файл:", main.__file__)

class TestWordCategory(unittest.TestCase):

    def test_get_name(self):
        category = WordCategory(
            "Animals",
            ["cat", "dog"]
        )

        self.assertEqual(
            category.get_name(),
            "Animals"
        )
    def test_random_word(self):
        words = ["cat", "dog", "lion"]

        category = WordCategory("Animals", words)

        self.assertIn(
            category.random_word(),
            words
        )

class TestGameSession(unittest.TestCase):

    def test_guess_opens_all_occurrences(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        result = session.guess("a")

        self.assertTrue(result)
        self.assertEqual(session.masked_word(), "_a_a_a")
        self.assertEqual(session.error_count(), 0)

    def test_repeated_correct_letter(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        session.guess("a")
        first_result = session.masked_word()

        session.guess("a")

        self.assertEqual(session.masked_word(), first_result)
        self.assertEqual(session.error_count(), 0)
        self.assertEqual(session.remaining_attempts(), 20)
        self.assertFalse(session.is_won())

    def test_wrong_letter(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        result = session.guess("z")

        self.assertFalse(result)
        self.assertEqual(session.error_count(), 1)
        self.assertEqual(session.wrong_letters(), ["z"])
        self.assertEqual(session.remaining_attempts(), 19)
        self.assertFalse(session.is_won())

    def test_repeated_wrong_letter(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        session.guess("z")
        session.guess("z")

        self.assertEqual(session.error_count(), 1)
        self.assertEqual(session.wrong_letters(), ["z"])
        self.assertEqual(session.remaining_attempts(), 19)

    def test_win_condition(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        self.assertFalse(session.is_won())

        session.guess("b")
        self.assertFalse(session.is_won())

        session.guess("a")
        self.assertFalse(session.is_won())

        session.guess("n")

        self.assertTrue(session.is_won())
        self.assertEqual(session.masked_word(), "banana")
        self.assertEqual(session.remaining_attempts(), 20)

    def test_loss_condition(self):
        category = WordCategory("Test", ["banana"])
        session = GameSession(category)

        wrong_letters = "cdefghijklmopqrstuvwxyz"[:20]

        for letter in wrong_letters[:-1]:
            session.guess(letter)

        self.assertEqual(session.error_count(), 19)
        self.assertFalse(session.is_lost())

        session.guess(wrong_letters[-1])

        self.assertEqual(session.error_count(), 20)
        self.assertEqual(session.remaining_attempts(), 0)
        self.assertTrue(session.is_lost())
        self.assertFalse(session.is_won())

class TestButton(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        pygame.font.init()

    def test_click_inside_button(self):
        button = Button(
            "Test",
            "test_action",
            pygame.Rect(10, 10, 100, 50),
            (0, 0, 0),
            (100, 100, 100),
            (255, 255, 255)
        )

        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=(20, 20)
        )

        self.assertEqual(
            button.handle_event(event),
            "test_action"
        )

    def test_click_outside_button(self):
        button = Button(
            "Test",
            "test_action",
            pygame.Rect(10, 10, 100, 50),
            (0, 0, 0),
            (100, 100, 100),
            (255, 255, 255)
        )

        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=(200, 200)
        )

        self.assertIsNone(
            button.handle_event(event)
        )
if __name__ == "__main__":
    unittest.main()