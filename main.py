from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-url")
def get_video_url(batch_id: str, subject_id: str, video_id: str):
  # 1. Aapke parameters se vidcloud ka URL banana
  target_url = f"http://vidcloud.eu.org/play.php?batch_id=698ad3519549b300a5e1cc6a&program_id=&subject_id=69b56a34e90793e4f312def2&video_id=6a4fcb24814153a332c34f98&typeId=1234567&video_type=new&play_type=Lecture"

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko)"
          " Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    # 2. Target page ko request bhejna
    response = requests.get(target_url, headers=headers, timeout=10)
    if response.status_code != 200:
      raise HTTPException(
          status_code=500, detail="Target website se connection nahi ho paya"
      )

    # 3. BeautifulSoup se encrypted URL nikalna
    soup = BeautifulSoup(response.text, "html.parser")
    enc_input = soup.find("input", {"id": "enc_video_url"})

    if enc_input and enc_input.get("value"):
      return {"success": True, "enc_video_url": enc_input.get("value")}
    else:
      raise HTTPException(
          status_code=404, detail="Encrypted URL page par nahi mila"
      )

  except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
