from flask import Blueprint

post_bp = Blueprint(
    "posts",
    __name__,
    template_folder="templates/posts",
)

from app.posts import views  # noqa: E402, F401
