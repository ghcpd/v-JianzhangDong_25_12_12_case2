FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    zip \
    && rm -rf /var/lib/apt/lists/*

# Copy application files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY input.py .
COPY input_backup.py .
COPY run_test.sh .
RUN chmod +x run_test.sh

# Create necessary directories
RUN mkdir -p config logs

# Create environment file template
RUN cat > .env << 'EOF'
PAYMENT_TOKEN=test_token_12345
MAIL_SERVER_KEY=test_mail_key_67890
INTERNAL_AUTH=test_auth_key_abcde
FLASK_DEBUG=false
EOF

# Default command
CMD ["/bin/bash"]
