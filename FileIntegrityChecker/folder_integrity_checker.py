import hashlib
import json
import os
import time

HASH_FILE = "hashes.json"
INTERVAL = 15   


def calculate_hash(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(4096)
            if not chunk:
                break
            sha256.update(chunk)
    return sha256.hexdigest()


def scan_folder(folder_path):
    hashes = {}
    for root, _, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            hashes[full_path] = calculate_hash(full_path)
    return hashes


def load_hashes():
    if not os.path.exists(HASH_FILE):
        return {}
    with open(HASH_FILE, "r") as f:
        return json.load(f)


def save_hashes(hashes):
    with open(HASH_FILE, "w") as f:
        json.dump(hashes, f, indent=4)


def monitor_folder(folder_path):
    print(f"Monitoring started for: {folder_path}")
    print(f"Checking every {INTERVAL} seconds...\n")

    if not load_hashes():
        print("Initial scan in progress...")
        save_hashes(scan_folder(folder_path))
        print("Baseline created. Monitoring...\n")

    while True:
        old_hashes = load_hashes()
        current_hashes = scan_folder(folder_path)

        for file in old_hashes:
            if file not in current_hashes:
                print(f"File deleted: {file}")
            elif old_hashes[file] != current_hashes[file]:
                print(f"File modified: {file}")

        for file in current_hashes:
            if file not in old_hashes:
                print(f"New file detected: {file}")

        save_hashes(current_hashes)
        time.sleep(INTERVAL)


if __name__ == "__main__":
    folder = input("Enter folder path to monitor: ")

    if os.path.isdir(folder):
        monitor_folder(folder)
    else:
        print("Invalid folder path")
