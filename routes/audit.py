
import os
import json

from datetime import datetime, timezone

from flask import Blueprint, jsonify, current_app
from flask_login import login_required, current_user


audit_bp = Blueprint(
    "audit",
    __name__,
    url_prefix="/audit"
)


def log_event(action, details=""):

    log_folder = os.path.join(
        current_app.root_path,
        "logs"
    )

    os.makedirs(log_folder, exist_ok=True)

    log_file = os.path.join(
        log_folder,
        "activity.jsonl"
    )

    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "action": str(action)[:100],
        "details": str(details)[:500]
    }

    with open(log_file, "a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")


@audit_bp.route("/", methods=["GET"])
@login_required
def view_logs():

    if current_user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can view audit logs."
        }), 403

    log_file = os.path.join(
        current_app.root_path,
        "logs",
        "activity.jsonl"
    )

    if not os.path.exists(log_file):
        return jsonify({
            "success": True,
            "logs": []
        })

    logs = []

    with open(log_file, "r", encoding="utf-8") as file:
        for line in file:
            try:
                logs.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    return jsonify({
        "success": True,
        "logs": logs[-100:][::-1]
    })
