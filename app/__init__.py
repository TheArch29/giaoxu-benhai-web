import os
from datetime import time

import click
from flask import Flask, render_template

from .config import Config, ProductionConfig
from .extensions import csrf, db, login_manager
from .models import THU_LABELS
from .utils import fmt_diem


def create_app(config_object=None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    if config_object is None:
        if os.environ.get("APP_ENV") == "production":
            if not os.environ.get("SECRET_KEY"):
                raise RuntimeError("Chạy production phải đặt biến SECRET_KEY.")
            config_object = ProductionConfig
        else:
            config_object = Config
    app.config.from_object(config_object)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from . import models

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    from .blueprints.admin import bp as admin_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.public import bp as public_bp
    from .blueprints.thieu_nhi import bp as thieu_nhi_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(thieu_nhi_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    app.jinja_env.filters["diem"] = fmt_diem
    app.jinja_env.filters["diem_o"] = lambda v: "–" if v is None else f"{v:.2f}"
    app.jinja_env.filters["ngay"] = lambda d: d.strftime("%d/%m/%Y") if d else ""
    app.jinja_env.filters["gio"] = lambda t: t.strftime("%H:%M") if t else ""
    app.jinja_env.filters["thu"] = lambda d: THU_LABELS[d.weekday()] if d else ""

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(_e):
        return render_template("errors/413.html"), 413

    register_cli(app)
    return app


def register_cli(app: Flask) -> None:
    from .models import GioLeThuong, User

    @app.cli.command("init-db")
    def init_db():
        """Tạo các bảng còn thiếu (không xóa dữ liệu cũ)."""
        db.create_all()
        click.echo("Đã tạo các bảng.")

    @app.cli.command("create-admin")
    @click.option("--username", prompt="Tên đăng nhập admin")
    @click.password_option(prompt="Mật khẩu admin")
    def create_admin(username, password):
        """Tạo tài khoản admin duy nhất của website."""
        if User.query.filter_by(role="admin").first():
            raise click.ClickException("Đã có tài khoản admin. Website chỉ có một admin.")
        if len(password) < app.config["MIN_PASSWORD_LENGTH"]:
            raise click.ClickException(
                f"Mật khẩu tối thiểu {app.config['MIN_PASSWORD_LENGTH']} ký tự."
            )
        admin = User(username=username.strip(), role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        click.echo(f"Đã tạo admin '{admin.username}'.")

    @app.cli.command("seed-gio-le")
    def seed_gio_le():
        """Nạp giờ lễ thường theo bản kế hoạch (chỉ chạy khi bảng đang trống)."""
        if GioLeThuong.query.first():
            raise click.ClickException("Bảng giờ lễ thường đã có dữ liệu, không nạp lại.")
        lich = []
        for thu in range(0, 6):  # Thứ 2 -> Thứ 7
            lich.append((thu, time(5, 0)))
            # Kế hoạch ghi "Chiều thứ 5: 18h00": hiểu là lễ chiều thứ 5 lúc 18h00
            # THAY CHO 17h30. Nếu thứ 5 có cả 2 lễ chiều, sửa lại trong trang admin.
            lich.append((thu, time(18, 0) if thu == 3 else time(17, 30)))
        for gio in (time(5, 0), time(7, 0), time(17, 0), time(19, 0)):  # Chủ nhật
            lich.append((6, gio))
        db.session.add_all(GioLeThuong(thu=thu, gio=gio) for thu, gio in lich)
        db.session.commit()
        click.echo(f"Đã nạp {len(lich)} giờ lễ thường.")
