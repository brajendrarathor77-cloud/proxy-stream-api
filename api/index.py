from flask import Flask, jsonify, request
import cloudscraper
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route('/')
def get_encrypted_url():
    # Default URL agar query mein na diya ho
    default_url = "http://vidcloud.eu.org/play.php?batch_id=698ad3519549b300a5e1cc6a&program_id=&subject_id=69b56a34e90793e4f312def2&video_id=6a4fcb24814153a332c34f98&typeId=1234567&video_type=new&play_type=Lecture"
    
    target_url = request.args.get('url', default_url)

    # Cloudscraper instance jo browser jaisa behave karta hai
    scraper = cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'android',
            'mobile': True
        }
    )

    try:
        response = scraper.get(target_url)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            enc_input = soup.find('input', {'id': 'enc_video_url'})
            
            if enc_input and enc_input.get('value'):
                return jsonify({
                    "status": "success",
                    "enc_video_url": enc_input['value']
                })
            else:
                return jsonify({
                    "status": "error",
                    "message": "enc_video_url input field nahi mila."
                }), 404
        else:
            return jsonify({
                "status": "error",
                "message": f"Blocked by server. Status code: {response.status_code}"
            }), response.status_code

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
