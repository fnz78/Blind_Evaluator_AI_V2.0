import fitz

pdf_path = "sample.pdf"   # put any PDF in project folder

try:
    doc = fitz.open(pdf_path)

    print("Total Pages:", len(doc))

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()

        print(f"\n--- PAGE {page_num + 1} ---")
        print(text[:1000])   # first 1000 characters
except FileNotFoundError:
    print(f"Error: Could not find '{pdf_path}'. Please make sure you have a PDF named 'sample.pdf' in the project folder.")
except Exception as e:
    print(f"An error occurred: {e}")
