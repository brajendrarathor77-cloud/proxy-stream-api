from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()


@app.get("/get-video")
def get_video(url: str):
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like"
          " Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
      )
  }

  try:
    # User dwara bheja gaya URL fetch karein
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
      raise HTTPException(
          status_code=400, detail="Target website load nahi ho payi."
      )

    # BeautifulSoup se HTML parse karein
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
