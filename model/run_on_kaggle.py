"""
Run FrameFix training on Kaggle GPU from local machine
Install: pip install kaggle
Setup: https://github.com/Kaggle/kaggle-api#api-credentials
"""

import os
import subprocess
import time

# 1. Push notebook to Kaggle
def upload_to_kaggle():
    print("📤 Uploading notebook to Kaggle...")
    subprocess.run([
        "kaggle", "kernels", "push",
        "-p", ".",  # Current directory
    ])

# 2. Monitor training
def monitor_training(kernel_slug):
    print("👁️  Monitoring training...")
    while True:
        result = subprocess.run(
            ["kaggle", "kernels", "status", kernel_slug],
            capture_output=True, text=True
        )
        print(result.stdout)

        if "complete" in result.stdout.lower():
            break

        time.sleep(60)  # Check every minute

# 3. Download results
def download_results(kernel_slug):
    print("📥 Downloading trained model...")
    subprocess.run([
        "kaggle", "kernels", "output", kernel_slug,
        "-p", "./trained_model"
    ])

if __name__ == "__main__":
    # Your Kaggle username
    username = "YOUR_USERNAME"
    kernel_name = "framefix-training"

    upload_to_kaggle()
    monitor_training(f"{username}/{kernel_name}")
    download_results(f"{username}/{kernel_name}")
