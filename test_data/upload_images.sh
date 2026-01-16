#!/bin/bash
# Simple script to copy images to the test_images folder

SOURCE_DIR="${1:-.}"
TARGET_DIR="../test_images/handwritten_prescriptions"

echo "Copying images from $SOURCE_DIR to $TARGET_DIR..."

# Create target directory if it doesn't exist
mkdir -p "$TARGET_DIR"

# Copy image files
find "$SOURCE_DIR" -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.pdf" \) -exec cp {} "$TARGET_DIR" \;

echo "Done! Images copied to $TARGET_DIR"
echo "Run: python batch_process_images.py to process them"

