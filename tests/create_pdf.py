from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

text = """Blind Evaluator AI Test

Question 1:
What is Artificial Intelligence?

Answer:
Artificial Intelligence is the simulation of human intelligence by machines."""

for line in text.split('\n'):
    pdf.cell(200, 10, txt=line, ln=1, align='L')

pdf.output("d:\\blind-evaluator\\sample.pdf")
print("sample.pdf generated successfully.")
