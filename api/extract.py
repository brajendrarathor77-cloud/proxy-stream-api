from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import requests
from bs4 import BeautifulSoup

DEFAULT_TARGET_URL = (
    "http://vidcloud.eu.org/play.php?batch_id=698ad3519549b300a5e1cc6a"
    "&program_id=&subject_id=69b56a34e90793e4f312def2"
    "&video_id=6a4fcb24814153a332c34f98&typeId=1234567"
    "&video_type=new&play_type=Lecture"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36"
    ),
    "Referer": "http://vidcloud.eu.org",
    "Origin": "http://vidcloud.eu.org",
}


def extract_enc_url(target_url: str) -> dict:
    resp = requests.get(target_url, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
        return {
            "success": True,
            "target_url": target_url,
            "enc_video_url": enc_input["value"],
        }

    return {
        "success": False,
        "target_url": target_url,
        "error": "enc_video_url input field not found",
    }


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        target_url = params.get("url", [DEFAULT_TARGET_URL])[0]

        try:
            payload = extract_enc_url(target_url)
            status_code = 200 if payload.get("success") else 404
        except requests.RequestException as exc:
            status_code = 502
            payload = {
                "success": False,
                "target_url": target_url,
                "error": f"Request failed: {exc}",
            }
        except Exception as exc:
            status_code = 500
            payload = {
                "success": False,
                "target_url": target_url,
                "error": str(exc),
            }

        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
