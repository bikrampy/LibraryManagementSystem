from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import HttpResponseForbidden, FileResponse, Http404, HttpResponseNotAllowed
from django.utils import timezone
from .forms import SignUpForm, BookForm, ProfileUpdateForm, LoginForm
from .models import Book, BookCopy, BorrowRecord
from django.contrib import messages

# ----- Public / Home -----

def home(request):
    return render(request, 'library/home.html')

def book_list(request):
    books = Book.objects.all().order_by('-created_at')
    return render(request, 'library/book_list.html', {'books': books})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    user_has_borrow = False
    if request.user.is_authenticated:
        user_has_borrow = BorrowRecord.objects.filter(
            copy__book=book, user=request.user, is_returned=False
        ).exists()
    context = {'book': book, 'user_has_borrow': user_has_borrow}
    return render(request, 'library/book_detail.html', context)

# Serve protected PDF
@login_required
def view_book_pdf(request, pk):
    book = get_object_or_404(Book, pk=pk)
    user = request.user
    allowed = False
    if user == book.publisher:
        allowed = True
    else:
        # check if user has an active borrow record
        if BorrowRecord.objects.filter(copy__book=book, user=user, is_returned=False).exists():
            allowed = True
    if not allowed:
        return HttpResponseForbidden('You are not allowed to view this book')
    if not book.pdf:
        raise Http404('No PDF available')
    return FileResponse(book.pdf.open('rb'), content_type='application/pdf')

# ----- Auth -----

def register(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.is_publisher:
                return redirect('publisher_admin')
            return redirect('user_dashboard')
    else:
        form = SignUpForm()
    return render(request, 'library/register.html', {'form': form})

from django.contrib.auth.forms import AuthenticationForm

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_publisher:
                return redirect('publisher_admin')
            return redirect('user_dashboard')
    else:
        form = LoginForm()
    return render(request, 'library/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('home')

# ----- Publisher Admin -----
@login_required
def publisher_admin(request):
    user = request.user
    if not user.is_publisher:
        return HttpResponseForbidden('Only publishers allowed')
    books = Book.objects.filter(publisher=user)
    # For each book, you can compute borrow stats in template
    return render(request, 'library/publisher_admin.html', {'books': books})

# Publisher can create book
@login_required
def create_book(request):
    if not request.user.is_publisher:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.publisher = request.user
            book.save()
            # create one copy by default
            BookCopy.objects.create(book=book)
            return redirect('publisher_admin')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form})

@login_required
def publisher_add_copy(request, book_id):
    # Only allow publishers
    if not request.user.is_publisher:
        return HttpResponseForbidden('Only publishers allowed')
    if request.method != 'POST':
        return HttpResponseForbidden('Invalid method')
    # Ensure the publisher owns the book
    book = get_object_or_404(Book, pk=book_id, publisher=request.user)
    BookCopy.objects.create(book=book)
    messages.success(request, 'Added a new copy')
    return redirect('publisher_admin')

@login_required
def publisher_mark_return(request, borrow_id):
    # Only allow publishers
    if not request.user.is_publisher:
        return HttpResponseForbidden('Only publishers allowed')
    if request.method != 'POST':
        return HttpResponseForbidden('Invalid method')
    br = get_object_or_404(BorrowRecord, pk=borrow_id)
    # ensure publisher owns the book
    if br.copy.book.publisher != request.user:
        return HttpResponseForbidden('Not allowed')
    if not br.is_returned:
        br.is_returned = True
        br.returned_at = timezone.now()
        br.save()
        br.copy.is_available = True
        br.copy.save()
    messages.success(request, 'Marked as returned')
    return redirect('publisher_admin')

# ----- User Dashboard & Borrowing -----
@login_required
def user_dashboard(request):
    borrows = BorrowRecord.objects.filter(user=request.user).order_by('-borrowed_at')
    return render(request, 'library/user_dashboard.html', {'borrows': borrows})

@login_required
def borrow_book(request, book_id):
    # Prevent publishers from borrowing
    if request.user.is_publisher:
        return HttpResponseForbidden("Publishers cannot borrow books.")

    book = get_object_or_404(Book, pk=book_id)
    # find an available copy
    copy = book.copies.filter(is_available=True).first()
    if not copy:
        # no copies available
        return render(request, 'library/book_detail.html', {'book': book, 'error': 'No copies available'})

    # create borrow record
    br = BorrowRecord.objects.create(copy=copy, user=request.user)
    copy.is_available = False
    copy.save()
    return redirect('user_dashboard')

@login_required
def return_book(request, borrow_id):
    br = get_object_or_404(BorrowRecord, pk=borrow_id, user=request.user)
    if br.is_returned:
        return redirect('user_dashboard')
    br.is_returned = True
    br.returned_at = timezone.now()
    br.save()
    br.copy.is_available = True
    br.copy.save()
    return redirect('user_dashboard')

# ----- Account -----
@login_required
def account_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('account')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'library/account.html', {'form': form})

@login_required
def read_book(request, pk):
    book = get_object_or_404(Book, pk=pk)

    # permission check (same as PDF)
    user = request.user
    allowed = False

    if user == book.publisher:
        allowed = True
    else:
        allowed = BorrowRecord.objects.filter(
            copy__book=book,
            user=user,
            is_returned=False
        ).exists()

    if not allowed:
        return HttpResponseForbidden("You are not allowed to read this book.")

    return render(request, "library/book_read.html", {"book": book})

@login_required
def publisher_edit_book(request, pk):
    """
    Allow the publisher who owns the book to edit title/description/pdf.
    Reuses book_form.html to keep UI consistent.
    """
    book = get_object_or_404(Book, pk=pk)

    # Security: only the publisher who owns the book can edit.
    if request.user != book.publisher:
        return HttpResponseForbidden("You are not allowed to edit this book.")

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully.')
            # Redirect back to publisher admin or book detail
            return redirect('publisher_admin')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = BookForm(instance=book)

    return render(request, 'library/book_form.html', {'form': form, 'editing': True, 'book': book})


# --- Delete book (publisher only) ---
@login_required
def publisher_delete_book(request, pk):
    """
    Delete a book (POST only). Show confirmation page for GET.
    """
    book = get_object_or_404(Book, pk=pk)

    if request.user != book.publisher:
        return HttpResponseForbidden("You are not allowed to delete this book.")

    if request.method == 'POST':
        # perform deletion
        book.delete()
        messages.success(request, 'Book deleted successfully.')
        return redirect('publisher_admin')

    # GET -> show a simple confirmation page
    return render(request, 'library/confirm_delete.html', {'object': book, 'type': 'book'})