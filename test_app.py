import unittest
from app import init_app_tables, authenticate_user, validate_cart_addition

class TestCinemaSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_app_tables()

    # Unit-тест 1: Проверка валидации корзины
    def test_unit_cart_validation(self):
        self.assertTrue(validate_cart_addition(2, 10))
        with self.assertRaises(ValueError):
            validate_cart_addition(15, 10)
        with self.assertRaises(ValueError):
            validate_cart_addition(0, 10)

    # Unit-тест 2: Проверка обработки пустого ввода при авторизации
    def test_unit_empty_login(self):
        with self.assertRaises(ValueError):
            authenticate_user("", "12345")

    # Black-box тест: Сценарий входа под существующим и несуществующим пользователем
    def test_blackbox_auth_scenario(self):
        valid = authenticate_user("admin", "admin123")
        self.assertIsNotNone(valid)
        self.assertEqual(valid[2], "admin")

        invalid = authenticate_user("hacker", "wrongpass")
        self.assertIsNone(invalid)

if __name__ == "__main__":
    unittest.main()
