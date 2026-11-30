from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-video")
def get_video(
    batchId: str, subjectId: str, scheduleId: str
):  # Aapke URL parameters
  # 1. Vidcloud ka URL construct karein jaisa termux mein kaam karta hai
  vidcloud_url = f"http://vidcloud.eu.org/play.php?batch_id={batchId}&program_id=&subject_id={subjectId}&video_id={scheduleId}&typeId=1234567&video_type=new&play_type=Lecture"

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko)"
          " Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    # 2. Request bhejein
    response = requests.get(vidcloud_url, headers=headers, timeout=10)

    if response.status_code != 200:
      raise HTTPException(
          status_code=500, detail="Failed to fetch from vidcloud"
      )

    # 3. HTML parse karke encrypted URL nikalein
    soup = BeautifulSoup(response.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      return {
          "status": "success",
          "batchId": batchId,
          "scheduleId": scheduleId,
          "enc_video_url": enc_input.get("value"),
      }
    else:
      raise HTTPException(
          status_code=404, detail="Encrypted URL not found in page"
      )

  except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
