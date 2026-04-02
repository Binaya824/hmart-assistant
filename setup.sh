#!/bin/bash
set -e

echo "Setting up Jarvis..."

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "Done. Run with: source venv/bin/activate && python main.py"
