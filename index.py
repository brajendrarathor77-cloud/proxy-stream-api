from flask import Flask, jsonify, request
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({"status": "running", "message": "Video Extractor API is live!"})

@app.route('/extract')
def extract_url():
    target_url = request.args.get('url')
    if not target_url:
        return jsonify({"error": "Please provide a target url using ?url=..."}), 400

    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36"
    }

    try:
        response = requests.get(target_url, headers=headers)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            enc_input = soup.find('input', {'id': 'enc_video_url'})
            
            if enc_input and enc_input.get('value'):
                return jsonify({"success": True, "enc_video_url": enc_input['value']})
            else:
                return jsonify({"success": False, "error": "enc_video_url not found on page."}), 404
        else:
            return jsonify({"success": False, "error": f"Failed to load page, status: {response.status_code}"}), 500

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
