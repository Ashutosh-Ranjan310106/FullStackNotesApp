import json
import yaml
from pathlib import Path
from urllib.parse import urlparse

COLLECTION_DIR = Path("postman/collections/noteapp_api_suite")
OUTPUT_FILE = "NoteApp.postman_collection.json"


def make_url(raw_url):
    return {
        "raw": raw_url
    }


def make_event(script):
    listen = "prerequest"

    script_type = script.get("type", "")
    if "afterResponse" in script_type:
        listen = "test"

    return {
        "listen": listen,
        "script": {
            "type": "text/javascript",
            "exec": script.get("code", "").splitlines()
        }
    }


# ---------- Collection ----------
with open(COLLECTION_DIR / "collection.yaml", "r", encoding="utf-8") as f:
    collection_yaml = yaml.safe_load(f)

collection = {
    "info": {
        "name": collection_yaml.get("name", "NoteApp API Suite"),
        "description": collection_yaml.get("description", ""),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "item": [],
    "variable": [],
    "event": []
}

# Variables
for var in collection_yaml.get("variables", []):
    collection["variable"].append({
        "key": var["key"],
        "value": str(var.get("value", ""))
    })

# Collection-level scripts
for script in collection_yaml.get("scripts", []):
    collection["event"].append(make_event(script))

# ---------- Requests ----------
request_files = sorted(
    COLLECTION_DIR.glob("*.request.yaml"),
    key=lambda p: p.name
)

for req_file in request_files:

    with open(req_file, "r", encoding="utf-8") as f:
        req = yaml.safe_load(f)

    request = {
        "name": req.get("name", req_file.stem),
        "request": {
            "method": req.get("method", "GET"),
            "header": [],
            "url": make_url(req.get("url", ""))
        },
        "event": []
    }

    # Headers
    for header in req.get("headers", []):
        request["request"]["header"].append({
            "key": header.get("key", ""),
            "value": header.get("value", "")
        })

    # Body
    body = req.get("body")
    if body and body.get("content"):
        request["request"]["body"] = {
            "mode": "raw",
            "raw": body["content"],
            "options": {
                "raw": {
                    "language": "json"
                }
            }
        }

    # Scripts
    for script in req.get("scripts", []):
        request["event"].append(make_event(script))

    collection["item"].append(request)

# ---------- Write file ----------
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(collection, f, indent=2)

print(f"Created {OUTPUT_FILE}")