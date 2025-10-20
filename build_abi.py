import argparse
from datetime import datetime
import json
import os

def main():
    t = datetime.now()
    def_version = t.strftime("%Y%m%d")

    parser = argparse.ArgumentParser(description='Merge individual ABI JSON files into a single JSON')
    parser.add_argument('-i', '--input-dir', help="the CSV list of tokens", default="repo")
    parser.add_argument('-v', '--version', help="the version in YYYYMMDD format", default=def_version)
    parser.add_argument('-o', '--output', help="the output directory", default="build/abi.json")
    args = parser.parse_args()

    db = {"version" : args.version, "timestamp": int(t.timestamp()), "abis": []}
    seen_abis = set()  # Track unique ABIs by their JSON string representation
    duplicate_count = 0

    for root, _, files in os.walk(args.input_dir):
        for file in files:
            if file.endswith(".json"):
                with open(os.path.join(root, file), 'r') as f:
                    abi_data = json.load(f)
                    # Convert ABI to string for comparison (normalize whitespace)
                    abi_string = json.dumps(abi_data, sort_keys=True)
                    
                    if abi_string not in seen_abis:
                        seen_abis.add(abi_string)
                        db["abis"].append(abi_data)
                    else:
                        duplicate_count += 1
                        print(f"Duplicate ABI found in {file}, skipping...")
    
    print(f"Deduplication complete: {duplicate_count} duplicate ABIs removed")
    
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(db, f)


if __name__ == "__main__":
    main()