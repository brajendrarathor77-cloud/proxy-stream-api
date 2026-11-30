from bs4 import BeautifulSoup
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


@app.route("/")
def home():
  return jsonify(
      {
        "status": "active",
        "usage": "/api?url=http://vidcloud.eu.org/play.php?batch_id=698ad3519549b300a5e1cc6a&program_id=&subject_id=69b56a34e90793e4f312def2&video_id=6a4fcb24814153a332c34f98&typeId=1234567&video_type=new&play_type=Lecture",
      }
  )


@app.route("/api", methods=["GET"])
def get_video_url():
  target_url = request.args.get("url")
  if not target_url:
    return jsonify({"error": "URL parameter is missing"}), 400

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like"
          " Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    response = requests.get(target_url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    # Encrypted video url nikalna jo input tag ke andar hota hai
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      encrypted_url = enc_input.get("value")
      return jsonify({"success": True, "enc_video_url": encrypted_url})
    else:
      return (
          jsonify({
              "success": False,
              "error": "Encrypted URL tag not found in the page.",
          }),
          404,
      )

  except Exception as e:
    return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
  app.run(debug=True)
