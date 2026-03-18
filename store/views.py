from django.shortcuts import render
from books.models import Book, Category, Author
from django.db.models import Count


def home(request):
    """Homepage view with featured content"""
    
    bestsellers = Book.objects.filter(
        is_bestseller=True, 
        is_active=True
    ).select_related('author', 'category')[:8]
    
    featured_books = Book.objects.filter(
        is_featured=True, 
        is_active=True
    ).select_related('author', 'category')[:4]
    
    latest_books = Book.objects.filter(
        is_latest=True, 
        is_active=True
    ).select_related('author', 'category')[:4]
    
    top_rated = Book.objects.filter(
        is_active=True
    ).order_by('-created_at')[:4]
    
    on_sale_books = Book.objects.filter(
        is_active=True,
        discount_percentage__gt=0
    ).select_related('author', 'category')[:6]
    
    categories = Category.objects.filter(
        is_active=True
    ).annotate(book_count=Count('books')).order_by('-book_count')[:6]
    
    popular_authors = Author.objects.annotate(
        book_count=Count('books')
    ).order_by('-book_count')[:6]

    context = {
        'bestsellers': bestsellers,
        'featured_books': featured_books,
        'latest_books': latest_books,
        'top_rated': top_rated,
        'on_sale_books': on_sale_books,
        'categories': categories,
        'popular_authors': popular_authors,
    }
    return render(request, 'store/index.html', context)

def shop(request):
    return render(request, 'store/shop.html')

def categories_list(request):
    return render(request, 'store/categories.html')

def contact(request):
    return render(request, 'store/contact.html') 
