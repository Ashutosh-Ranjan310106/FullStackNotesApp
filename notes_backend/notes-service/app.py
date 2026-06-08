"""
Notes Service  — full CRUD for notes, pinning, search, and categories.
Runs on port 5002.
"""
import os
import sys
import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient, DESCENDING
from bson import ObjectId

from shared.utils import require_auth, success, error

app = Flask(__name__)
CORS(app)

# ── MongoDB connection ────────────────────────────────────────────────────────
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/notesapp")
client = MongoClient(MONGO_URI)
db = client.get_default_database()
notes_col = db["notes"]

# Indexes
notes_col.create_index([("user_id", 1), ("created_at", DESCENDING)])
notes_col.create_index([("user_id", 1), ("is_pinned", DESCENDING)])
notes_col.create_index([("title", "text"), ("content", "text")])


# ── Helpers ───────────────────────────────────────────────────────────────────

def note_to_dict(note: dict) -> dict:
    return {
        "id":         str(note["_id"]),
        "user_id":    note["user_id"],
        "title":      note.get("title", ""),
        "content":    note.get("content", ""),
        "category":   note.get("category", ""),
        "color":      note.get("color", "#ffffff"),
        "is_pinned":  note.get("is_pinned", False),
        "created_at": note["created_at"].isoformat(),
        "updated_at": note["updated_at"].isoformat(),
    }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/notes", methods=["GET"])
@require_auth
def get_notes():
    """
    GET /notes
    Query params:
      - search    : full-text search in title/content
      - category  : filter by category
      - pinned    : 'true' to show only pinned notes
      - page      : page number (default 1)
      - per_page  : results per page (default 20, max 100)
    """
    query = {"user_id": request.user_id}

    # Search
    search = request.args.get("search", "").strip()
    if search:
        query["$or"] = [
            {"title":   {"$regex": search, "$options": "i"}},
            {"content": {"$regex": search, "$options": "i"}},
        ]

    # Category filter
    category = request.args.get("category", "").strip()
    if category:
        query["category"] = category

    # Pinned filter
    if request.args.get("pinned", "").lower() == "true":
        query["is_pinned"] = True

    # Pagination
    try:
        page     = max(1, int(request.args.get("page", 1)))
        per_page = min(100, max(1, int(request.args.get("per_page", 20))))
    except ValueError:
        return error("page and per_page must be integers")

    skip  = (page - 1) * per_page
    total = notes_col.count_documents(query)

    cursor = (
        notes_col.find(query)
        .sort([("is_pinned", DESCENDING), ("updated_at", DESCENDING)])
        .skip(skip)
        .limit(per_page)
    )

    notes = [note_to_dict(n) for n in cursor]

    return success(
        {
            "notes":    notes,
            "total":    total,
            "page":     page,
            "per_page": per_page,
            "pages":    (total + per_page - 1) // per_page,
        }
    )


@app.route("/notes/<note_id>", methods=["GET"])
@require_auth
def get_note(note_id):
    try:
        oid = ObjectId(note_id)
    except Exception:
        return error("Invalid note ID", 400)

    note = notes_col.find_one({"_id": oid, "user_id": request.user_id})
    if not note:
        return error("Note not found", 404)

    return success(note_to_dict(note))


@app.route("/notes", methods=["POST"])
@require_auth
def create_note():
    data = request.get_json(silent=True) or {}

    title   = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title and not content:
        return error("At least a title or content is required")

    now = datetime.datetime.utcnow()
    new_note = {
        "user_id":    request.user_id,
        "title":      title,
        "content":    content,
        "category":   data.get("category", "").strip(),
        "color":      data.get("color", "#ffffff"),
        "is_pinned":  bool(data.get("is_pinned", False)),
        "created_at": now,
        "updated_at": now,
    }

    result = notes_col.insert_one(new_note)
    note   = notes_col.find_one({"_id": result.inserted_id})
    return success(note_to_dict(note), "Note created", 201)


@app.route("/notes/<note_id>", methods=["PUT"])
@require_auth
def update_note(note_id):
    try:
        oid = ObjectId(note_id)
    except Exception:
        return error("Invalid note ID", 400)

    note = notes_col.find_one({"_id": oid, "user_id": request.user_id})
    if not note:
        return error("Note not found", 404)

    data    = request.get_json(silent=True) or {}
    updates = {"updated_at": datetime.datetime.utcnow()}

    allowed = {"title", "content", "category", "color", "is_pinned"}
    for field in allowed:
        if field in data:
            value = data[field]
            if field == "is_pinned":
                updates[field] = bool(value)
            elif field == "color":
                updates[field] = str(value)
            else:
                updates[field] = str(value).strip()

    notes_col.update_one({"_id": oid}, {"$set": updates})
    note = notes_col.find_one({"_id": oid})
    return success(note_to_dict(note), "Note updated")


@app.route("/notes/<note_id>", methods=["DELETE"])
@require_auth
def delete_note(note_id):
    try:
        oid = ObjectId(note_id)
    except Exception:
        return error("Invalid note ID", 400)

    result = notes_col.delete_one({"_id": oid, "user_id": request.user_id})
    if result.deleted_count == 0:
        return error("Note not found", 404)

    return success(message="Note deleted")


@app.route("/notes/<note_id>/pin", methods=["PATCH"])
@require_auth
def toggle_pin(note_id):
    try:
        oid = ObjectId(note_id)
    except Exception:
        return error("Invalid note ID", 400)

    note = notes_col.find_one({"_id": oid, "user_id": request.user_id})
    if not note:
        return error("Note not found", 404)

    new_state = not note.get("is_pinned", False)
    notes_col.update_one(
        {"_id": oid},
        {"$set": {"is_pinned": new_state, "updated_at": datetime.datetime.utcnow()}},
    )
    note = notes_col.find_one({"_id": oid})
    return success(note_to_dict(note), f"Note {'pinned' if new_state else 'unpinned'}")


@app.route("/notes/categories", methods=["GET"])
@require_auth
def get_categories():
    """Return distinct categories for the current user."""
    categories = notes_col.distinct("category", {"user_id": request.user_id})
    categories = [c for c in categories if c]  # remove empty strings
    return success({"categories": sorted(categories)})


@app.route("/notes/health", methods=["GET"])
def health():
    return jsonify({"service": "notes-service", "status": "ok"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("NOTES_SERVICE_PORT", 5002))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false") == "true")
