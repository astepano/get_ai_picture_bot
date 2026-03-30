from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

YANDEX_DISK_PUBLIC_KEY = "https://disk.yandex.ru/d/7Gih9fvlR33XEg"

def get_files():
    api_url = "https://cloud-api.yandex.net/v1/disk/public/resources"
    params = {
        "public_key": YANDEX_DISK_PUBLIC_KEY,
        "limit": 100,
        "fields": "_embedded.items.name,_embedded.items.size,_embedded.items.type,_embedded.items.mime_type,_embedded.items.path,_embedded.items.preview"
    }
    response = requests.get(api_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    items = data.get("_embedded", {}).get("items", [])
    return [i for i in items if i.get("type") == "file"]

@app.route("/api/files")
def list_files():
    try:
        files = get_files()
        return jsonify({"ok": True, "files": files})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/api/download")
def get_download():
    path = request.args.get("path")
    if not path:
        return jsonify({"ok": False, "error": "No path provided"}), 400
    try:
        api_url = "https://cloud-api.yandex.net/v1/disk/public/resources/download"
        params = {"public_key": YANDEX_DISK_PUBLIC_KEY, "path": path}
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return jsonify({"ok": True, "href": data.get("href")})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
