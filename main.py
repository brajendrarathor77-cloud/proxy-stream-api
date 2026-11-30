from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-url")
def get_video_url(batch_id: str, subject_id: str, video_id: str):
  target_url = f"https://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id=&subject_id={subject_id}&topic_id=&video_id={video_id}&typeId=1234567&video_type=new&play_type=Lecture"
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko)"
          " Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  response = requests.get(target_url, headers=headers)
  if response.status_code != 200:
    raise HTTPException(status_code=500, detail="Target site error")

  soup = BeautifulSoup(response.text, "html.parser")
  enc_input = soup.find("input", {"id": "enc_video_url"})

  if enc_input and enc_input.get("value"):
    return {"success": True, "enc_video_url": enc_input.get("value")}
  else:
    raise HTTPException(status_code=404, detail="Encrypted URL not found")
