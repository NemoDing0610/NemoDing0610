#!/bin/bash
# A simple script to run the congressional trades scraper

# Get the directory where the script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Run the python scraper from that directory, and log the output
python3 "$DIR/scraper.py" >> "$DIR/scraper.log" 2>&1
