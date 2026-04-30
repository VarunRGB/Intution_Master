import requests
import json
import time
import random
from bs4 import BeautifulSoup

# Use a high-quality User-Agent to look like a real Chrome browser
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
}

def get_problems():
    print("Step 1: Fetching problem list from API...")
    try:
        # The API usually isn't protected by the 403 shield
        r = requests.get("https://codeforces.com/api/problemset.problems", headers=HEADERS)
        data = r.json()
    except Exception as e:
        print(f"API Error: {e}")
        return

    # Filter 1500-1900
    all_problems = [p for p in data['result']['problems'] if 'rating' in p and 1500 <= p['rating'] <= 1900]
    
    # Let's try to grab 50 problems to start
    subset = all_problems[:50] 
    final_db = []
    
    # Use a session to persist cookies (looks more like a human)
    session = requests.Session()
    
    print(f"Step 2: Scraping {len(subset)} problems with stealth...")

    for p in subset:
        url = f"https://codeforces.com/problemset/problem/{p['contestId']}/{p['index']}"
        print(f"Reading: {p['name']}...", end=" ", flush=True)
        
        try:
            # RANDOM JITTER: Wait between 3 to 6 seconds. 
            # This is slow, but it prevents the 403 ban.
            time.sleep(random.uniform(3.1, 6.2)) 
            
            resp = session.get(url, headers=HEADERS, timeout=10)
            
            if resp.status_code == 403:
                print("BLOCKED (403). Stopping to save IP reputation.")
                break 
                
            if resp.status_code != 200:
                print(f"FAIL ({resp.status_code})")
                continue
                
            soup = BeautifulSoup(resp.text, 'html.parser')
            statement = soup.find('div', class_='problem-statement')
            
            if not statement:
                print("FAIL (No statement found)")
                continue

            # Extract full HTML chunks
            header = statement.find('div', class_='header')
            description_div = header.find_next_sibling('div')
            input_spec = statement.find('div', class_='input-specification')

            # Basic HTML cleanup for the PWA
            desc_html = str(description_div).replace('$$$', '$')
            const_html = str(input_spec).replace('$$$', '$') if input_spec else "Standard Constraints"

            final_db.append({
                "title": p['name'],
                "desc": desc_html,
                "constraints": const_html,
                "tags": p['tags'],
                "difficulty": str(p['rating'])
            })
            print("DONE")
            
        except Exception as e:
            print(f"ERROR: {e}")

    # Save whatever we managed to get
    with open('problems_db.json', 'w', encoding='utf-8') as f:
        json.dump(final_db, f, indent=4, ensure_ascii=False)
    
    print(f"\nFinished! {len(final_db)} problems saved.")

if __name__ == "__main__":
    get_problems()