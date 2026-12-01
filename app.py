from bs4 import BeautifulSoup
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
  return jsonify(
      {"status": "active", "message": "Video API is running successfully!"}
  )


@app.route("/get-video", methods=["GET"])
def get_video_url():
  batch_id = request.args.get("batchId")
  subject_id = request.args.get("subjectId")
  schedule_id = request.args.get("scheduleId")

  if not batch_id or not subject_id or not schedule_id:
    return (
        jsonify({"error": "Missing parameters (batchId, subjectId, scheduleId)"}),
        400,
    )

  vidcloud_url = f"http://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id=&subject_id={subject_id}&video_id={schedule_id}&typeId=1234567&video_type=new&play_type=Lecture"

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
          " like Gecko) Chrome/122.0.0.0 Safari/537.36"
      ),
      "Accept-Language": "en-US,en;q=0.9",
  }

  try:
    response = requests.get(vidcloud_url, headers=headers, timeout=10)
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
              "message": "Encrypted URL tag not found on page",
          }),
          404,
      )

  except Exception as e:
    return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000)
