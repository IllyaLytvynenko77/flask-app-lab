import unittest
from app import create_app, db, bcrypt
from app.users.models import User


class AuthSystemTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            existing = User(
                username="existing_user",
                email="existing@example.com",
                password=bcrypt.generate_password_hash("secret123").decode("utf-8"),
            )
            db.session.add(existing)
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    # 1. Views Tests: коректне завантаження сторінок реєстрації та входу
    def test_register_and_login_pages_load(self):
        reg_resp = self.client.get("/register")
        self.assertEqual(reg_resp.status_code, 200)
        self.assertIn(b"Register Now", reg_resp.data)

        login_resp = self.client.get("/login")
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b"Login", login_resp.data)

    # 2. Тестування збереження користувача у БД при реєстрації з хешуванням пароля
    def test_user_registration_saves_to_db_with_hashed_password(self):
        resp = self.client.post(
            "/register",
            data={
                "username": "oscar_dev",
                "email": "oscar@gmail.com",
                "password": "mysecretpassword",
                "confirm_password": "mysecretpassword",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Account created for oscar_dev!", resp.data)

        with self.app.app_context():
            user = db.session.scalar(db.select(User).where(User.email == "oscar@gmail.com"))
            self.assertIsNotNone(user)
            self.assertEqual(user.username, "oscar_dev")
            self.assertNotEqual(user.password, "mysecretpassword")
            self.assertTrue(user.password.startswith("$2b$"))
            self.assertTrue(user.check_password("mysecretpassword"))

    # 3. Тестування валідації дублікатів email / username
    def test_duplicate_registration_validation(self):
        resp = self.client.post(
            "/register",
            data={
                "username": "existing_user",
                "email": "existing@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("вже існує".encode("utf-8"), resp.data)

        with self.app.app_context():
            count = len(db.session.scalars(db.select(User)).all())
            self.assertEqual(count, 1)

    # 4. Тестування входу, доступу до захищених сторінок і виходу користувача
    def test_login_account_users_and_logout_flow(self):
        # Анонімний користувач перенаправляється на /login при спробі відкрити /account та /users
        anon_account = self.client.get("/account")
        self.assertEqual(anon_account.status_code, 302)
        self.assertIn("/login", anon_account.headers["Location"])

        anon_users = self.client.get("/users")
        self.assertEqual(anon_users.status_code, 302)
        self.assertIn("/login", anon_users.headers["Location"])

        # Вхід з правильними даними
        login_resp = self.client.post(
            "/login",
            data={
                "email": "existing@example.com",
                "password": "secret123",
                "remember": "y",
            },
            follow_redirects=True,
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b"Welcome, existing_user!", login_resp.data)
        self.assertIn(b"Logout", login_resp.data)
        self.assertNotIn(b">Register<", login_resp.data)

        # Перевірка сторінки списку всіх користувачів
        users_resp = self.client.get("/users")
        self.assertEqual(users_resp.status_code, 200)
        self.assertIn(b"Users List (1)", users_resp.data)
        self.assertIn(b"existing@example.com", users_resp.data)

        # Вихід із системи
        logout_resp = self.client.get("/logout", follow_redirects=True)
        self.assertEqual(logout_resp.status_code, 200)
        self.assertIn(b"You have successfully logged out.", logout_resp.data)

        # Після виходу сторінка /account знову недоступна без входу
        after_logout = self.client.get("/account")
        self.assertEqual(after_logout.status_code, 302)

    # 5. Тестування невдалого входу з неправильним паролем
    def test_invalid_login_fails(self):
        resp = self.client.post(
            "/login",
            data={
                "email": "existing@example.com",
                "password": "wrongpassword",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Error: Invalid email or password.", resp.data)


if __name__ == "__main__":
    unittest.main()
