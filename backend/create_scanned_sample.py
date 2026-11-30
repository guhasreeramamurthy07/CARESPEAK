
import fitz
from PIL import Image, ImageDraw, ImageFont

# Create an image containing sample discharge instructions
image = Image.new("RGB", (1600, 2000), "white")
draw = ImageDraw.Draw(image)

font_path = r"C:\Windows\Fonts\arial.ttf"
font = ImageFont.truetype(font_path, 48)
title_font = ImageFont.truetype(font_path, 65)

draw.text((100, 100), "SAMPLE DISCHARGE SUMMARY", fill="black", font=title_font)

instructions = [
    "Patient: Demo Patient",
    "",
    "Discharge Instructions:",
    "",
    "1. Follow the medicine schedule",
    "   provided by your healthcare team.",
    "",
    "2. Attend your scheduled follow-up",
    "   appointment.",
    "",
    "3. Contact your healthcare team if",
    "   you have questions about recovery.",
    "",
    "This is fictional data for software testing."
]

y = 300

for line in instructions:
    draw.text((100, y), line, fill="black", font=font)
    y += 110

# Save the scanned page as an image
image.save("scanned_sample.png")

# Convert image into an image-only PDF
pdf = fitz.open()
page = pdf.new_page(width=595, height=842)

page.insert_image(
    page.rect,
    filename="scanned_sample.png"
)

pdf.save("scanned_sample.pdf")
pdf.close()

print("Scanned sample PDF created successfully!")
