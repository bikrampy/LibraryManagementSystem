from django.core.management.base import BaseCommand
from django.utils import timezone
from library.models import BorrowRecord

class Command(BaseCommand):
    help = 'Automatically mark overdue borrows as returned if past due_date'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        overdue = BorrowRecord.objects.filter(is_returned=False, due_date__lte=now)
        count = 0
        for b in overdue:
            b.is_returned = True
            b.returned_at = now
            b.save()
            copy = b.copy
            copy.is_available = True
            copy.save()
            count += 1
        self.stdout.write(self.style.SUCCESS(f'Processed {count} overdue borrows.'))
