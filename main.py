from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-video")
def get_video(batch_id: str, subject_id: str, schedule_id: str):
  # Aapke bataye hue format ke mutabiq Vidcloud URL automatic banega
  vidcloud_url = (
      f"http://vidcloud.eu.org/play.php?batch_id={batch_id}"
      f"&subject_id={subject_id}&video_id={schedule_id}"
      "&typeId=1234567&video_type=new&play_type=Lecture"
  )

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like"
          " Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    response = requests.get(vidcloud_url, headers=headers, timeout=15)
    if response.status_code != 200:
      raise HTTPException(
          status_code=500, detail="Failed to fetch from vidcloud"
      )

    # BeautifulSoup se HTML parse karke enc_video_url nikalna
    soup = BeautifulSoup(response.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      return {"success": True, "enc_video_url": enc_input.get("value")}
    else:
      raise HTTPException(
          status_code=404, detail="Encrypted video URL not found"
      )
  except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
