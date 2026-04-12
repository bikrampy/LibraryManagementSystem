from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:book_id>/borrow/', views.borrow_book, name='borrow_book'),
    path('borrow/<int:borrow_id>/return/', views.return_book, name='return_book'),
    path('pdf/<int:pk>/', views.view_book_pdf, name='view_book_pdf'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('publisher/book/<int:book_id>/add_copy/', views.publisher_add_copy, name='publisher_add_copy'),
    path('publisher/borrow/<int:borrow_id>/mark_return/', views.publisher_mark_return, name='publisher_mark_return'),
    path('publisher/admin/', views.publisher_admin, name='publisher_admin'),
    path('publisher/book/create/', views.create_book, name='create_book'),
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('account/', views.account_view, name='account'),
    path('books/<int:pk>/read/', views.read_book, name='read_book'),
    path('publisher/book/<int:pk>/edit/', views.publisher_edit_book, name='publisher_edit_book'),
    path('publisher/book/<int:pk>/delete/', views.publisher_delete_book, name='publisher_delete_book'),
]