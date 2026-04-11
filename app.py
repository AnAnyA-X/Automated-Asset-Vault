from flask import Flask, render_template, request, url_for
import os
import requests
import json
from bs4 import BeautifulSoup

# Flask initialize - static folder ko explicit rasta diya hai
app = Flask(__name__, static_folder='static')

# Folder Setup: Jahan images save hongi
DOWNLOAD_FOLDER = os.path.join('static', 'downloads')
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def home():
    # Yeh aapka main portal dikhayega
    return render_template('index.html')

@app.route('/get_pics', methods=['POST'])
def get_pics():
    char_name = request.form.get('character')
    # Agar mood select kiya hai toh use query mein add karenge
    mood = request.form.get('mood', '') 
    num_pics = int(request.form.get('num_pics', 5))
    
    # Folder name cleaner (Spaces ko underscore se badlo)
    safe_name = char_name.replace(" ", "_")
    char_folder = os.path.join(DOWNLOAD_FOLDER, safe_name)
    
    if not os.path.exists(char_folder):
        os.makedirs(char_folder)

    # Bing Search Query: Ab ye Mood ke saath aur accurate hoga
    # Example: "Xiao Zhan smiling The Untamed HD"
    search_query = f"{char_name} {mood} The Untamed HD aesthetic"
    search_url = f"https://www.bing.com/images/search?q={search_query}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    }
    
    downloaded_paths = []
    
    try:
        response = requests.get(search_url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        image_elements = soup.find_all("a", {"class": "iusc"})

        for i, el in enumerate(image_elements[:num_pics]):
            try:
                m_data = json.loads(el["m"])
                img_url = m_data["murl"]
                
                # Image download logic
                img_data = requests.get(img_url, timeout=10).content
                filename = f"{safe_name}_{i+1}.jpg"
                file_path = os.path.join(char_folder, filename)
                
                with open(file_path, 'wb') as f:
                    f.write(img_data)
                
                # Sahi path bhejna jo HTML samajh sake
                # Hum 'downloads/folder/file' bhej rahe hain kyunki static Flask handle kar lega
                web_path = f"downloads/{safe_name}/{filename}"
                downloaded_paths.append(web_path)
                
            except Exception as e:
                print(f"Skipping image {i}: {e}")
                continue

        # Results page par data bhejna
        return render_template('results.html', char=char_name, images=downloaded_paths)

    except Exception as e:
        return f"Arre Ananya, cultivation mein error aa gaya: {e}"

if __name__ == '__main__':
    app.run(debug=True)