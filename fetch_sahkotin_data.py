import requests
import json
import os

def fetch_and_save_data(year):
    url = f"https://sahkotin.fi/prices?start={year}-01-01T00:00:00.000Z&end={year}-12-31T23:59:59.000Z&fix"
    print(f"Fetching data for {year} from: {url}")
    
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        prices = data.get('prices', [])
        print(f"Received {len(prices)} hours of data for {year}.")
        
        # Ensure data directory exists
        os.makedirs('data', exist_ok=True)
        
        # Save to file
        filename = f"data/sahkotin_{year}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
            
        print(f"Successfully saved to {filename}")
    else:
        print(f"Failed to fetch data for {year}. Status Code: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    fetch_and_save_data(2024)
    fetch_and_save_data(2025)
