"""
API Gateway  — single entry point for the React frontend.
Proxies all requests to Auth Service (port 5001) and Notes Service (port 5002).
Runs on port 5000 (the value of VITE_API_URL).

The gateway also handles CORS in one place so the downstream services
don't need to worry about browser preflight requests.
"""
import os
import requests
from flask import Flask, request, jsonify, Response
from flask_cors import CORS

app = Flask(__name__)

# Allow all origins in development; restrict in production via CORS_ORIGINS env var
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
CORS(app, resources={r"/*": {"origins": CORS_ORIGINS}}, supports_credentials=True)

AUTH_SERVICE_URL  = os.environ.get("AUTH_SERVICE_URL",  "http://localhost:5001")
NOTES_SERVICE_URL = os.environ.get("NOTES_SERVICE_URL", "http://localhost:5002")

TIMEOUT = 10  # seconds


# ── Proxy helper ──────────────────────────────────────────────────────────────

def _proxy(target_url: str) -> Response:
    """Forward the incoming request to a downstream service and stream back the response."""
    method  = request.method
    headers = {k: v for k, v in request.headers if k.lower() != "host"}
    data    = request.get_data()
    params  = request.args

    try:
        resp = requests.request(
            method,
            target_url,
            headers=headers,
            data=data,
            params=params,
            timeout=TIMEOUT,
            allow_redirects=False,
        )
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Downstream service unavailable"}), 503
    except requests.exceptions.Timeout:
        return jsonify({"error": "Downstream service timed out"}), 504

    # Strip hop-by-hop headers
    excluded = {"content-encoding", "transfer-encoding", "connection", "keep-alive"}
    response_headers = {
        k: v for k, v in resp.headers.items() if k.lower() not in excluded
    }

    return Response(resp.content, status=resp.status_code, headers=response_headers)


# ── Auth routes ───────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    return _proxy(f"{AUTH_SERVICE_URL}/auth/register")


@app.route("/api/login", methods=["POST"])
def login():
    return _proxy(f"{AUTH_SERVICE_URL}/auth/login")


@app.route("/api/me", methods=["GET", "PUT"])
def me():
    return _proxy(f"{AUTH_SERVICE_URL}/auth/me")


@app.route("/api/change-password", methods=["PUT"])
def change_password():
    return _proxy(f"{AUTH_SERVICE_URL}/auth/change-password")


# ── Notes routes ──────────────────────────────────────────────────────────────

@app.route("/api/notes", methods=["GET", "POST"])
def notes():
    return _proxy(f"{NOTES_SERVICE_URL}/notes")


@app.route("/api/notes/categories", methods=["GET"])
def note_categories():
    return _proxy(f"{NOTES_SERVICE_URL}/notes/categories")


@app.route("/api/notes/<note_id>", methods=["GET", "PUT", "DELETE"])
def note(note_id):
    return _proxy(f"{NOTES_SERVICE_URL}/notes/{note_id}")


@app.route("/api/notes/<note_id>/pin", methods=["PATCH"])
def pin_note(note_id):
    return _proxy(f"{NOTES_SERVICE_URL}/notes/{note_id}/pin")


# ── Health / root ─────────────────────────────────────────────────────────────

@app.route("/api/health", methods=["GET"])
def health():
    results = {}
    for name, url in [("auth-service", AUTH_SERVICE_URL), ("notes-service", NOTES_SERVICE_URL)]:
        try:
            r = requests.get(f"{url}/{name.split('-')[0]}/health", timeout=3)
            results[name] = r.json()
        except Exception:
            results[name] = {"status": "unreachable"}

    all_ok = all(v.get("status") == "ok" for v in results.values())
    return jsonify({"gateway": "ok", "services": results}), 200 if all_ok else 503


@app.route("/", methods=["GET"])
def root():
    return jsonify({"message": "NoteApp API Gateway", "version": "1.0.0"})


if __name__ == "__main__":
    port = int(os.environ.get("GATEWAY_PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false") == "true")
