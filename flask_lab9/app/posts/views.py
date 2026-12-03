from flask import render_template
from sqlalchemy.orm import joinedload
from app import db
from app.posts import post_bp
from app.posts.models import Post


@post_bp.route("", methods=["GET"])
@post_bp.route("/", methods=["GET"])
def all_posts():
    stmt = (
        db.select(Post)
        .options(joinedload(Post.user))
        .where(Post.is_active.is_(True))
        .order_by(Post.posted.desc())
    )
    posts = db.session.scalars(stmt).all()
    return render_template("posts.html", posts=posts)
