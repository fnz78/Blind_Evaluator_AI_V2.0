import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"D:\blind-evaluator\models\tesseract\tesseract.exe"

def test_ocr():
    print("Tesseract configured successfully.")
    print("Tesseract version:", pytesseract.get_tesseract_version())
    print("\nTo extract text from an image, you can use:")
    print("text = pytesseract.image_to_string(Image.open('path_to_your_image.jpg'))")

if __name__ == '__main__':
    test_ocr()
