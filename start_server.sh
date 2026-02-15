#!/bin/bash

# Startup script for Titan-Ledger
# This script ensures all services are running before starting the API

echo "============================================================"
echo "🚀 TITAN-LEDGER STARTUP SCRIPT"
echo "============================================================"

# Step 1: Check if Docker is running
echo ""
echo "Step 1: Checking Docker status..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "💡 Please start Docker Desktop and try again"
    exit 1
fi
echo "✅ Docker is running"

# Step 2: Start Docker Compose services
echo ""
echo "Step 2: Starting Docker Compose services..."
docker-compose up -d

if [ $? -ne 0 ]; then
    echo "❌ Failed to start Docker Compose services"
    exit 1
fi
echo "✅ Docker services started"

# Step 3: Wait for PostgreSQL to be ready (increased wait time)
echo ""
echo "Step 3: Waiting for PostgreSQL to be ready (15 seconds)..."
sleep 15

# Test database connection
python scripts/debug_connection.py
if [ $? -ne 0 ]; then
    echo "❌ Database connection failed"
    exit 1
fi

# Step 4: Check port 8000 (but don't kill Docker processes)
echo ""
echo "Step 4: Checking port 8000..."
PIDS=$(lsof -ti :8000 2>/dev/null)
if [ ! -z "$PIDS" ]; then
    echo "⚠️  Port 8000 is in use by:"
    for PID in $PIDS; do
        PROC_NAME=$(ps -p $PID -o comm= 2>/dev/null)
        if [[ "$PROC_NAME" == *"docker"* ]] || [[ "$PROC_NAME" == *"Docker"* ]]; then
            echo "   PID $PID: $PROC_NAME (Docker process - skipping)"
        else
            echo "   PID $PID: $PROC_NAME (will terminate)"
            kill $PID 2>/dev/null
            sleep 1
        fi
    done
fi
echo "✅ Port check complete"

# Step 5: Start FastAPI server
echo ""
echo "Step 5: Starting FastAPI server..."
echo "============================================================"
uvicorn app.main:app --host 0.0.0.0 --port 8000
