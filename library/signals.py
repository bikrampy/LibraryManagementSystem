from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Book
from .utils import generate_pdf_previews

@receiver(post_save, sender=Book)
def on_book_saved(sender, instance, created, **kwargs):
    # Whenever a PDF is uploaded/changed, regenerate previews
    if instance.pdf:
        # In production, you might want to offload this to Celery
        generate_pdf_previews(instance)