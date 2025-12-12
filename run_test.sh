#!/bin/bash

FILE=$1
if [ -z "$FILE" ]; then
    echo "Usage: $0 <file.py>"
    exit 1
fi

# Test script for input.py
# Assumes app is running on localhost:5000

# Function to test endpoint
test_endpoint() {
    local url=$1
    local expected_status=$2
    local response=$(curl -s -o /dev/null -w "%{http_code}" "$url")
    if [ "$response" -eq "$expected_status" ]; then
        echo "PASS: $url returned $response"
        return 0
    else
        echo "FAIL: $url returned $response, expected $expected_status"
        return 1
    fi
}

# Start the app in background
python3 $FILE &
APP_PID=$!

# Wait for app to start
sleep 2

# Run tests
FAIL_COUNT=0

# Test auth with valid input (simplified)
curl -X POST -H "Content-Type: application/json" -d '{"username":"test"}' http://localhost:5000/auth > /dev/null 2>&1 || ((FAIL_COUNT++))

# Test profile with invalid uid
test_endpoint "http://localhost:5000/profile?id=invalid" 200 || ((FAIL_COUNT++))

# Test transfer with invalid payload
curl -X POST -H "Content-Type: application/json" -d '{"target":"test","amount":"notnumber"}' http://localhost:5000/transfer > /dev/null 2>&1 || ((FAIL_COUNT++))

# Test config with invalid path
curl -X POST -H "Content-Type: application/json" -d '{"file":"../../../etc/passwd"}' http://localhost:5000/config | grep -q "Invalid file path" || ((FAIL_COUNT++))

# Test export with invalid name
test_endpoint "http://localhost:5000/export?name=invalid@name" 400 || ((FAIL_COUNT++))

# Kill app
kill $APP_PID 2>/dev/null

if [ $FAIL_COUNT -eq 0 ]; then
    echo "TEST PASSED"
    exit 0
else
    echo "TEST FAILED"
    exit 1
fi