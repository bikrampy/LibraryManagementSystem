from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, PublisherProfile, Book, BookCopy, BorrowRecord

class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Extra', {'fields': ('is_publisher',)}),
    )

admin.site.register(User, UserAdmin)
admin.site.register(PublisherProfile)
admin.site.register(Book)
admin.site.register(BookCopy)
admin.site.register(BorrowRecord)