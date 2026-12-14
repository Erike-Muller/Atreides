"""
deploy.py -- uploads this whole project to your Hugging Face Space. Owner: Person 4.

Usage (from the project folder, with the virtual environment active):
    pip install huggingface_hub
    python deploy.py YOUR_HF_USERNAME/YOUR_SPACE_NAME

It asks for a Hugging Face access token (Write permission) the first time.
Running it again simply uploads the newest versions of the files.
"""
import getpass
import os
import sys

from huggingface_hub import HfApi

if len(sys.argv) != 2 or "/" not in sys.argv[1]:
    sys.exit("Usage: python deploy.py USERNAME/SPACE_NAME")

repo_id = sys.argv[1]
token = os.environ.get("HF_TOKEN") or getpass.getpass("Paste your Hugging Face WRITE token (hidden): ").strip()

api = HfApi(token=token)
api.upload_folder(
    folder_path=".",
    repo_id=repo_id,
    repo_type="space",
    ignore_patterns=[".venv/*", "**/__pycache__/*", "*.pyc", ".git/*", "qiskit_companion/*", "backup_before_ui/*", "scratch/*"],
    commit_message="Update app",
)
print(f"Uploaded. Watch the build at https://huggingface.co/spaces/{repo_id}")
