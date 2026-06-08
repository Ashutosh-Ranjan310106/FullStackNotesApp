"""
Auth Service  — handles user registration, login, and profile.
Runs on port 5001.
"""
import os
import sys
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from bson import ObjectId
import bcrypt

from shared.utils import generate_token, require_auth, success, error

app = Flask(__name__)
CORS(app)

# ── MongoDB connection ────────────────────────────────────────────────────────
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/notesapp")
client = MongoClient(MONGO_URI)
db = client.get_default_database()
users_col = db["users"]

# Unique index on email
users_col.create_index("email", unique=True)



# ── Helpers ───────────────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def user_to_dict(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "first_name": user.get("first_name", ""),
        "last_name": user.get("last_name", ""),
        "full_name": user.get("full_name", ""),
    }


def validate_email(email: str) -> bool:
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", email))


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    first_name = data.get("first_name", "").strip()
    last_name = data.get("last_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not first_name or not last_name or not email or not password:
        return error("first_name, last_name, email, and password are required")

    if not validate_email(email):
        return error("Invalid email address")

    if len(password) < 6:
        return error("Password must be at least 6 characters")

    new_user = {
        "email": email,
        "password": hash_password(password),
        "first_name": first_name,
        "last_name": last_name,
        "full_name": f"{first_name} {last_name}".strip(),
    }

    try:
        result = users_col.insert_one(new_user)

    except DuplicateKeyError:
        return error("A user with that email already exists", 409)

    user = users_col.find_one({"_id": result.inserted_id})

    token = generate_token(str(user["_id"]), email)  # ✅ changed

    return success(
        {
            "user": user_to_dict(user),
            "access_token": token,
        },
        "Registration successful",
        201,
    )
@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return error("email and password are required")

    user = users_col.find_one({"email": email})

    if not user or not verify_password(password, user["password"]):
        return error("Invalid email or password", 401)

    token = generate_token(str(user["_id"]), email)  # ✅ changed

    return success(
        {
            "user": user_to_dict(user),
            "access_token": token,
        },
        "Login successful",
    )
@app.route("/auth/me", methods=["GET"])
@require_auth
def get_me():
    user = users_col.find_one({"_id": ObjectId(request.user_id)})
    if not user:
        return error("User not found", 404)
    return success(user_to_dict(user))


@app.route("/auth/me", methods=["PUT"])
@require_auth
def update_me():
    data = request.get_json(silent=True) or {}
    updates = {}

    if "full_name" in data:
        updates["full_name"] = data["full_name"].strip()

    if not updates:
        return error("No valid fields to update")

    users_col.update_one(
        {"_id": ObjectId(request.user_id)},
        {"$set": updates}
    )

    user = users_col.find_one({"_id": ObjectId(request.user_id)})
    return success(user_to_dict(user), "Profile updated")

@app.route("/auth/change-password", methods=["PUT"])
@require_auth
def change_password():
    data = request.get_json(silent=True) or {}
    old_pwd = data.get("old_password", "")
    new_pwd = data.get("new_password", "")

    if not old_pwd or not new_pwd:
        return error("old_password and new_password are required")
    if len(new_pwd) < 6:
        return error("New password must be at least 6 characters")

    user = users_col.find_one({"_id": ObjectId(request.user_id)})
    if not verify_password(old_pwd, user["password"]):
        return error("Current password is incorrect", 401)

    users_col.update_one(
        {"_id": ObjectId(request.user_id)},
        {"$set": {"password": hash_password(new_pwd)}},
    )
    return success(message="Password changed successfully")


@app.route("/auth/health", methods=["GET"])
def health():
    return jsonify({"service": "auth-service", "status": "ok"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("AUTH_SERVICE_PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false") == "true")
