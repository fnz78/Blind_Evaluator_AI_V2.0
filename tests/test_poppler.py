from pdf2image import convert_from_path

pdf_path = r"D:\blind-evaluator\sample.pdf"

poppler_path = r"D:\blind-evaluator\models\poppler\Library\bin"

images = convert_from_path(
    pdf_path,
    poppler_path=poppler_path
)

print(f"Total pages: {len(images)}")

# Save first page as image
images[0].save("first_page.jpg", "JPEG")

print("PDF converted successfully!")
