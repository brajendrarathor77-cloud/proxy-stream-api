from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-video")
def get_video(
    batch_id: str,
    subject_id: str,
    schedule_id: str,
    program_id: str = "",
    typeId: str = "1234567",
    video_type: str = "new",
    play_type: str = "Lecture",
):
  # Target URL khud construct karein
  target_url = (
      f"https://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id={program_id}"
      f"&subject_id={subject_id}&video_id={schedule_id}&typeId={typeId}"
      f"&video_type={video_type}&play_type={play_type}"
  )

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like"
          " Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    response = requests.get(target_url, headers=headers)
    if response.status_code != 200:
      raise HTTPException(
          status_code=400, detail="Target website load nahi ho payi."
      )

    soup = BeautifulSoup(response.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      return {"success": True, "enc_video_url": enc_input.get("value")}
    else:
      raise HTTPException(
          status_code=404, detail="Encrypted video URL nahi mila page par."
      )

  except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
