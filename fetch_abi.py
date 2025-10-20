import argparse
import csv
import json
import os
import requests
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def create_session():
    session = requests.Session()
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

def fetch_json(chain, address, apikey, out):
    session = create_session()
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            url = f"https://api.etherscan.io/v2/api?module=contract&action=getabi&address={address}&chainid={chain}&apikey={apikey}"
            res = session.get(url, timeout=30).json()
            
            if res["status"] == "1":
                with open(out, 'w') as f:
                    json.dump(json.loads(res["result"]), f, indent=2)
                return True
            else:
                print(f"Warning: Couldn't fetch ABI for contract {address} on chain {chain} from Etherscan. Status: {res.get('status')}, Message: {res.get('message', 'Unknown error')}")
                return False
                
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for contract {address} on chain {chain}: {str(e)}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                print(f"All attempts failed for contract {address} on chain {chain}")
                return False
    
    return False

def main():
    parser = argparse.ArgumentParser(description='Fetch and store ABI files from a CSV list')
    parser.add_argument('-l', '--csv-list', help="the CSV list of tokens", default="abi_list.csv")
    parser.add_argument('-k', '--api-key', help="the Etherscan API key file", default=".etherscan_apikey")
    parser.add_argument('-o', '--output', help="the output directory", default="repo")
    args = parser.parse_args()

    api_key = None

    with open(args.api_key, 'r') as f:
        api_key = f.read().strip()

    with open(args.csv_list, 'r', newline='') as f:
        reader = csv.reader(f)
        total_contracts = 0
        fetched_contracts = 0
        skipped_contracts = 0
        
        for row in reader:
            total_contracts += 1
            output = os.path.join(args.output, f"{row[0]}.json")
            if not os.path.exists(output):
                if fetch_json(row[1], row[2], api_key, output):
                    fetched_contracts += 1
                    print(f"Successfully fetched ABI for {row[0]} ({row[2]})")
                else:
                    skipped_contracts += 1
                # Add delay between requests to avoid rate limiting
                time.sleep(0.2)
            else:
                print(f"ABI for {row[0]} already exists, skipping...")
        
        print(f"\nSummary:")
        print(f"Total contracts: {total_contracts}")
        print(f"Successfully fetched: {fetched_contracts}")
        print(f"Skipped (failed): {skipped_contracts}")
        print(f"Already existed: {total_contracts - fetched_contracts - skipped_contracts}")

if __name__ == "__main__":
    main()