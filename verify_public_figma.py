import requests
import json
import sys

def check_public_endpoint(file_key):
    url = f"https://www.figma.com/file/{file_key}/?format=json"
    print(f"Fetching: {url}")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            html_content = response.text
            print(f"Response Length: {len(html_content)}")
            
            # Look for common patterns for embedded data
            patterns = [
                "data-initial-state",
                "window.INITIAL_STATE",
                "figma.embedded_data",
                "viewerData"
            ]
            
            for pattern in patterns:
                if pattern in html_content:
                    print(f"Found pattern: {pattern}")
                    
            # Try to find large JSON blobs
            import re
            # Look for script tags with JSON content
            scripts = re.findall(r'<script[^>]*>(.*?)</script>', html_content, re.DOTALL)
            print(f"Found {len(scripts)} script tags")
            
            for i, script in enumerate(scripts):
                if "INITIAL_OPTIONS" in script:
                    print(f"Found INITIAL_OPTIONS in script {i}")
                    try:
                        # The script content is likely just the JSON object or an assignment
                        # It seems to start with {"INITIAL_OPTIONS": ...
                        json_data = json.loads(script)
                        print("Successfully parsed JSON!")
                        print(f"Top-level keys: {list(json_data.keys())}")
                        
                        # Check for document data
                        # It might be nested under 'INITIAL_OPTIONS' or 'file_data'
                        if 'INITIAL_OPTIONS' in json_data:
                            opts = json_data['INITIAL_OPTIONS']
                            print(f"INITIAL_OPTIONS keys: {list(opts.keys())}")
                            
                            # Look for anything resembling a document
                            # Sometimes it's in 'viewerData' or 'file'
                        
                        # Save for deep inspection
                        with open("figma_public_data.json", "w", encoding="utf-8") as f:
                            json.dump(json_data, f, indent=2)
                        print("Saved data to figma_public_data.json")
                        break
                    except Exception as e:
                        print(f"JSON parse error: {e}")
        else:
            print(f"Failed: {response.status_code}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Use the example key provided by the user
    check_public_endpoint("7uIttMBAbouYtaeGMOmt3V")
