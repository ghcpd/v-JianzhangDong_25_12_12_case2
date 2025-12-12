#!/bin/bash

# Install Python if not present
if ! command -v python3 &> /dev/null; then
    echo "Python3 not found. Installing..."
    # Assuming Ubuntu/Debian
    sudo apt update
    sudo apt install -y python3 python3-pip
fi

# Install dependencies
pip3 install -r requirements.txt

# Set environment variables (example)
export PAYMENT_TOKEN="your_secure_token"
export MAIL_SERVER_KEY="your_mail_key"
export INTERNAL_AUTH="your_internal_auth"

echo "Setup complete. Run python3 input.py to start the app."