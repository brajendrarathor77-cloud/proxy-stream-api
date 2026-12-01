from bs4 import BeautifulSoup
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


@app.route("/")
def home():
  return jsonify({"status": "online", "message": "API is running!"})


@app.route("/get-video", methods=["GET"])
def get_video_url():
  batch_id = request.args.get("batchId")
  subject_id = request.args.get("subjectId")
  schedule_id = request.args.get("scheduleId")

  if not batch_id or not subject_id or not schedule_id:
    return jsonify({"error": "Missing parameters"}), 400

  vidcloud_url = f"http://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id=&subject_id={subject_id}&video_id={schedule_id}&typeId=1234567&video_type=new&play_type=Lecture"

  # Ek session create karein taaki cookies maintain rahein
  session = requests.Session()

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
          " like Gecko) Chrome/122.0.0.0 Safari/537.36"
      ),
      "Accept": (
          "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
      ),
      "Accept-Language": "en-US,en;q=0.9",
      "Referer": "http://vidcloud.eu.org/",
      "Connection": "keep-alive",
  }

  try:
    # Pehle main domain par hit karke session cookie generate karein
    session.get("http://vidcloud.eu.org/", headers=headers, timeout=10)

    # Ab actual play URL par request bhejein
    response = session.get(vidcloud_url, headers=headers, timeout=15)
    soup = BeautifulSoup(response.text, "html.parser")

    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      return jsonify({
          "status": "success",
          "encrypted_url": enc_input.get("value"),
      })
    else:
      return (
          jsonify({
              "status": "error",
              "message": (
                  "Target site is blocking Render cloud IP or returned"
                  " protection page."
              ),
          }),
          403,
      )

  except Exception as e:
    return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000)
