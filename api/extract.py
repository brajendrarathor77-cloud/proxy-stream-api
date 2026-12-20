from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import requests
from bs4 import BeautifulSoup

TARGET_ORIGIN = "http://vidcloud.eu.org"

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        target_url = params.get("url", [None])[0]

        if not target_url:
            self._send_json(400, {"success": False, "error": "Missing 'url' query parameter"})
            return

        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36",
            "Origin": TARGET_ORIGIN,
            "Referer": TARGET_ORIGIN + "/"
        }

        try:
            res = requests.get(target_url, headers=headers, timeout=15)
            if res.status_code != 200:
                self._send_json(res.status_code, {"success": False, "error": f"Upstream status {res.status_code}"})
                return

            soup = BeautifulSoup(res.text, "html.parser")
            enc_input = soup.find("input", {"id": "enc_video_url"})

            if enc_input and enc_input.get("value"):
                self._send_json(200, {
                    "success": True,
                    "enc_video_url": enc_input["value"]
                })
            else:
                self._send_json(404, {
                    "success": False,
                    "error": "enc_video_url input not found"
                })
        except Exception as e:
            self._send_json(500, {"success": False, "error": str(e)})

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
