from flask import Blueprint

cli_bp = Blueprint("cli", __name__)

from . import routes  # noqa: E402,F401
