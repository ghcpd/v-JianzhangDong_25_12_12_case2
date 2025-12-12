#!/bin/bash
# Setup script for Linux/macOS

echo "=== Security Audit Environment Setup ==="
echo "Creating Python virtual environment..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing required packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p config
mkdir -p logs

# Create environment file template
if [ ! -f .env ]; then
    cat > .env << 'EOF'
# Environment variables for secure application
PAYMENT_TOKEN=your_payment_token_here
MAIL_SERVER_KEY=your_mail_server_key_here
INTERNAL_AUTH=your_internal_auth_key_here
FLASK_DEBUG=false
EOF
    echo "Created .env file - please update with actual credentials"
else
    echo ".env file already exists"
fi

echo "=== Setup Complete ==="
echo "To activate the environment, run: source venv/bin/activate"
echo "To run tests, execute: ./run_test.sh"
