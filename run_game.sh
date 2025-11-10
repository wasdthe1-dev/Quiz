#!/bin/bash

echo "Starting Premium Guessing Game..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed!"
    echo "Please install Python 3.7+ from https://python.org"
    echo
    read -p "Press Enter to exit..."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not installed!"
    echo "Please install pip to manage Python packages"
    echo
    read -p "Press Enter to exit..."
    exit 1
fi

# Check if requirements are installed
if ! python3 -c "import customtkinter" &> /dev/null; then
    echo "Installing required packages..."
    pip3 install -r requirements.txt
    echo
fi

# Run the game
python3 main.py

echo
echo "Game closed. Thank you for playing!"
read -p "Press Enter to exit..."