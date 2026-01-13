import pytesseract
from PIL import Image

def extract_text_from_image(path):
    image = Image.open(path)
    return pytesseract.image_to_string(image)
