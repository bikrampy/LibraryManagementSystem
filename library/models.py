from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils import timezone
import uuid
from datetime import timedelta


def book_pdf_upload_to(instance, filename):
    return f'books/{instance.publisher.id}/{uuid.uuid4().hex}_{filename}'

class User(AbstractUser):
    is_publisher = models.BooleanField(default=False)

    def __str__(self):
        return self.get_full_name() or self.username

class PublisherProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f'PublisherProfile({self.user})'

class Book(models.Model):
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    publisher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='published_books')
    pdf = models.FileField(upload_to=book_pdf_upload_to, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    preview_page_1 = models.ImageField(upload_to='previews/', null=True, blank=True)
    preview_page_2 = models.ImageField(upload_to='previews/', null=True, blank=True)
    preview_page_3 = models.ImageField(upload_to='previews/', null=True, blank=True)

    def copies_count(self):
        return self.copies.count()

    def borrowed_count(self):
        return self.copies.filter(is_available=False).count()

    def __str__(self):
        return self.title

class BookCopy(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='copies')
    identifier = models.CharField(max_length=100, default=uuid.uuid4)
    is_available = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.book.title} - {self.identifier}'

class BorrowRecord(models.Model):
    copy = models.ForeignKey(BookCopy, on_delete=models.CASCADE, related_name='borrows')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrows')
    borrowed_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.due_date:
            self.due_date = (self.borrowed_at or timezone.now()) + timedelta(days=15)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.copy} borrowed by {self.user}'