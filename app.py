from bs4 import BeautifulSoup
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


@app.route("/")
def home():
  return "API is running successfully!"


@app.route("/get-video", methods=["GET"])
def get_video():
  # Frontend se parameters lena (jo aapke schedule-details URL mein hain)
  batch_id = request.args.get("batchId")
  subject_id = request.args.get("subjectId")
  schedule_id = request.args.get("scheduleId")

  if not batch_id or not subject_id or not schedule_id:
    return jsonify(
        {"error": "Missing parameters! batchId, subjectId, scheduleId chahiye."}
    ), 400

  # Wahi URL banana jo aap Termux mein use kar rahe hain
  target_url = f"http://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id=&subject_id={subject_id}&video_id={schedule_id}&typeId=1234567&video_type=new&play_type=Lecture"

  headers = {
      "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
  }

  try:
    response = requests.get(target_url, headers=headers, timeout=10)

    if response.status_code != 200:
      return jsonify(
          {
              "error": f"Failed to fetch page, status code: {response.status_code}"
          }
      ), 500

    # BeautifulSoup se encrypted URL nikalna
    soup = BeautifulSoup(response.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      encrypted_url = enc_input.get("value")
      return jsonify({"status": "success", "enc_video_url": encrypted_url})
    else:
      return jsonify(
          {"error": "Encrypted URL input tag page par nahi mila."}
      ), 404

  except Exception as e:
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000)
