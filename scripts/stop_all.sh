#!/bin/bash
# Script to stop all running services

echo "Stopping all services..."

# Kill FastAPI (port 8000)
if lsof -ti:8000 > /dev/null 2>&1; then
    kill -9 $(lsof -ti:8000) 2>/dev/null
    echo "✓ Stopped FastAPI (port 8000)"
else
    echo "  No process on port 8000"
fi

# Kill Django (port 8001)
if lsof -ti:8001 > /dev/null 2>&1; then
    kill -9 $(lsof -ti:8001) 2>/dev/null
    echo "✓ Stopped Django (port 8001)"
else
    echo "  No process on port 8001"
fi

# Kill React (port 3000)
if lsof -ti:3000 > /dev/null 2>&1; then
    kill -9 $(lsof -ti:3000) 2>/dev/null
    echo "✓ Stopped React (port 3000)"
else
    echo "  No process on port 3000"
fi

echo ""
echo "All services stopped!"

