from flask import Blueprint, render_template

bp = Blueprint("web", __name__)


@bp.get("/")
def send_page():
    return render_template("send.html", page="send")


@bp.get("/users")
def users_page():
    return render_template("users.html", page="users")


@bp.get("/devices")
def devices_page():
    return render_template("devices.html", page="devices")


@bp.get("/history")
def history_page():
    return render_template("history.html", page="history")


@bp.get("/runs")
def runs_page():
    return render_template("runs.html", page="runs")
