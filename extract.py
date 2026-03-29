from pypdf import PdfReader
reader = PdfReader(r'c:\Users\Jukka\.gemini\antigravity\scratch\bess_calculator\background material\energies-19-01056.pdf')
text = ''.join([page.extract_text() for page in reader.pages])
with open(r'c:\Users\Jukka\.gemini\antigravity\scratch\bess_calculator\background material\pdf_text.txt', 'w', encoding='utf-8') as f:
    f.write(text)
print("Done extracting.", len(text), "characters.")
