import fitz  # PyMuPDF
from django.core.files.base import ContentFile


def generate_pdf_previews(book):
    """Generate up to 3 preview PNGs for the given book.pdf
    Saves into book.preview_page_1/2/3 fields and saves the book.
    Requires PyMuPDF (fitz).
    """
    if not book.pdf:
        return
    try:
        pdf_bytes = book.pdf.open('rb').read()
        doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        for i in range(min(3, doc.page_count)):
            page = doc.load_page(i)
            pix = page.get_pixmap(dpi=150)
            img_bytes = pix.tobytes(output='png')
            fname = f'preview_{book.id}_{i+1}.png'
            django_file = ContentFile(img_bytes, name=fname)
            if i == 0:
                book.preview_page_1.save(fname, django_file, save=False)
            elif i == 1:
                book.preview_page_2.save(fname, django_file, save=False)
            elif i == 2:
                book.preview_page_3.save(fname, django_file, save=False)
        book.save()
    except Exception as e:
        # Log in real app
        print('Preview generation failed:', e)