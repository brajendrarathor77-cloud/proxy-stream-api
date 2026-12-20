from urllib.parse import urlencode
from flask import Flask, jsonify, request
from bs4 import BeautifulSoup
import requests

app = Flask(__name__)

BASE_PLAY_URL = "http://vidcloud.eu.org/play.php"
TARGET_ORIGIN = "http://vidcloud.eu.org"


@app.route("/", defaults={"path": ""}, methods=["GET"])
@app.route("/<path:path>", methods=["GET"])
def extract(path):
    params = request.args.to_dict()
    if not params:
        return jsonify({
            "error": "Query parameters missing",
            "example": "/api?batch_id=...&subject_id=...&video_id=...&video_type=new&play_type=Lecture"
        }), 400

    target_url = f"{BASE_PLAY_URL}?{urlencode(params)}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36",
        "Origin": TARGET_ORIGIN,
        "Referer": TARGET_ORIGIN + "/",
    }

    try:
        resp = requests.get(target_url, headers=headers, timeout=15)
        if resp.status_code != 200:
            return jsonify({
                "success": False,
                "status_code": resp.status_code,
                "message": "Failed to load target page"
            }), 502

        soup = BeautifulSoup(resp.text, "html.parser")
        enc_input = soup.find("input", {"id": "enc_video_url"})
        enc_url = enc_input.get("value") if enc_input else None

        if enc_url:
            return jsonify({
                "success": True,
                "enc_video_url": enc_url
            })

        return jsonify({
            "success": False,
            "message": "enc_video_url input field not found (auth/cookies or JS rendering may be required)"
        }), 404

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
