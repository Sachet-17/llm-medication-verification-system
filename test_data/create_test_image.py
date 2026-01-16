"""
Script to create a simple test prescription image
Run this to generate a test image for OCR testing
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_test_prescription_image():
    """Create a simple prescription image for testing"""
    # Create image
    width, height = 800, 600
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # Try to use a font, fallback to default if not available
    try:
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    except:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw prescription text
    y_position = 50
    
    # Header
    draw.text((50, y_position), "PRESCRIPTION", fill='black', font=font_large)
    y_position += 50
    
    # Patient info
    draw.text((50, y_position), "Patient: John Doe", fill='black', font=font_medium)
    y_position += 40
    
    # Medications
    medications = [
        "1. Aspirin 81mg - Take once daily",
        "2. Metformin 500mg - Take twice daily with meals",
        "3. Lisinopril 10mg - Take once daily in morning"
    ]
    
    for med in medications:
        draw.text((50, y_position), med, fill='black', font=font_small)
        y_position += 35
    
    # Footer
    y_position += 30
    draw.text((50, y_position), "Dr. Smith", fill='black', font=font_medium)
    y_position += 30
    draw.text((50, y_position), "Date: 2024-01-15", fill='black', font=font_small)
    
    # Save image
    output_path = "test_prescription.png"
    image.save(output_path)
    print(f"Test prescription image created: {output_path}")
    print("You can now upload this image to test OCR functionality")
    
    return output_path

if __name__ == "__main__":
    create_test_prescription_image()

