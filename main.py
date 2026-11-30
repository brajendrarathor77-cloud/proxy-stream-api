from bs4 import BeautifulSoup
import requests

url = "http://vidcloud.eu.org/play.php?batch_id={batch_id}&program_id=&subject_id={subject_id}&video_id={schedule_id}&typeId=1234567&video_type=new&play_type=Lecture"
headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
}

response = requests.get(url, headers=headers)

# BeautifulSoup se HTML parse karein
soup = BeautifulSoup(response.text, "html.parser")

# enc_video_url wale input tag ko dhoondhein
enc_input = soup.find("input", {"id": "enc_video_url"})

if enc_input:
  print("\n--- Poora Encrypted Video URL ---")
  print(enc_input.get("value"))
else:
  print("Tag nahi mila.")
