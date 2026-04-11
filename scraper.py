import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://en.wikipedia.org/wiki/The_Untamed_(TV_series)"

print("🚀 Starting the robot... visiting Wikipedia...")

# 1. Page fetch karo
try:
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')

    # 2. Wikipedia ki saari tables dhoondo
    tables = soup.find_all('table', {'class': 'wikitable'})

    if not tables:
        print("❌ Error: Wikipedia page par koi table nahi mili!")
    else:
        cast_list = []
        
        # 3. Har table mein check karo (Sect by Sect)
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]: # Pehli row (header) skip karo
                cols = row.find_all(['td', 'th'])
                if len(cols) >= 2:
                    # Pehla column actor, doosra character
                    actor = cols[0].get_text(strip=True)
                    character = cols[1].get_text(strip=True)
                    
                    # Sirf wahi rows lo jo kaam ki hain (filter out garbage)
                    if actor and character and "Cast" not in actor:
                        cast_list.append({"Actor": actor, "Character": character})

        # 4. Result dikhao
        if cast_list:
            df = pd.DataFrame(cast_list)
            print(f"\n✅ SUCCESS! Found {len(cast_list)} cast members.")
            print("-" * 30)
            print(df.head(20)) # Pehle 20 actors dikhayega
            df.to_csv("untamed_cast.csv", index=False)
            print("-" * 30)
            print("📂 File saved as 'untamed_cast.csv'")
        else:
            print("❌ Data toh mila par list khali reh gayi!")

except Exception as e:
    print(f"❌ Kuch gadbad ho gayi: {e}")