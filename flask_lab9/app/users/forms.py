from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Regexp
from app import db
from app.users.models import User


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Ім'я користувача є обов'язковим."),
            Length(min=4, max=16, message="Ім'я користувача має містити від 4 до 16 символів."),
            Regexp(
                r"^[A-Za-z][A-Za-z0-9_.]*$",
                message="Username must have only letters, numbers, dots or underscores.",
            ),
        ],
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Електронна пошта є обов'язковою."),
            Email(message="Введіть коректну адресу електронної пошти."),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Пароль є обов'язковим."),
            Length(min=6, message="Пароль має містити щонайменше 6 символів."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Підтвердіть пароль."),
            EqualTo("password", message="Паролі повинні збігатися."),
        ],
    )
    submit = SubmitField("Register Now")

    def validate_username(self, username):
        user = db.session.scalar(db.select(User).where(User.username == username.data))
        if user:
            raise ValidationError(f"Користувач з таким іменем {username.data} вже існує.")

    def validate_email(self, email):
        user = db.session.scalar(db.select(User).where(User.email == email.data))
        if user:
            raise ValidationError(f"Користувач з таким емейлом {email.data} вже існує.")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введіть електронну пошту."),
            Email(message="Некоректний формат email."),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Введіть пароль.")],
    )
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")
