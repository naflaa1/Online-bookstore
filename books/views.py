from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Book, Category, Author, Review


def home_view(request):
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
    ).annotate(book_count=Count('books'))
    
    # Blog feature removed; keep variables for template compatibility
    latest_posts = []
    testimonials = []
    
    context = {
        'bestsellers': bestsellers,
        'featured_books': featured_books,
        'latest_books': latest_books,
        'top_rated': top_rated,
        'on_sale_books': on_sale_books,
        'categories': categories,
        'latest_posts': latest_posts,
        'testimonials': testimonials,
    }
    return render(request, 'index.html', context)


def shop_view(request):
    """Shop page with all books and filtering options"""
    
    books = Book.objects.filter(
        is_active=True
    ).select_related('author', 'category')
    
    categories = Category.objects.filter(
        is_active=True
    ).annotate(book_count=Count('books'))
    
    authors = Author.objects.annotate(
        book_count=Count('books')
    ).filter(book_count__gt=0)

    # Filter by language
    languages = (Book.objects.filter(is_active=True)
        .values_list('language', flat=True)
        .distinct()
        .order_by('language')
    )
    language = request.GET.get('language')
    if language:
        books = books.filter(language=language)

    # Filter by category
    category_slug = request.GET.get('category')
    if category_slug:
        books = books.filter(category__slug=category_slug)

    # Filter by author
    author_slug = request.GET.get('author')
    if author_slug:
        books = books.filter(author__slug=author_slug)

    # Filter by price range
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        books = books.filter(price__gte=min_price)
    if max_price:
        books = books.filter(price__lte=max_price)

    # Filter by availability
    in_stock = request.GET.get('in_stock')
    if in_stock == 'true':
        books = books.filter(stock__gt=0)

    # Filter by discount/sale
    on_sale = request.GET.get('on_sale')
    if on_sale == 'true':
        books = books.filter(discount_percentage__gt=0)

    # Sorting
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        books = books.order_by('price')
    elif sort_by == 'price_high':
        books = books.order_by('-price')
    elif sort_by == 'newest':
        books = books.order_by('-created_at')
    elif sort_by == 'oldest':
        books = books.order_by('created_at')
    elif sort_by == 'name_asc':
        books = books.order_by('title')
    elif sort_by == 'name_desc':
        books = books.order_by('-title')
    elif sort_by == 'popular':
        books = books.annotate(
            review_count=Count('reviews')
        ).order_by('-review_count')

    # Pagination
    paginator = Paginator(books, 12)
    page = request.GET.get('page')
    
    try:
        books = paginator.page(page)
    except PageNotAnInteger:
        books = paginator.page(1)
    except EmptyPage:
        books = paginator.page(paginator.num_pages)

    context = {
        'books': books,
        'categories': categories,
        'authors': authors,
        'languages': languages,
        'current_category': category_slug,
        'current_author': author_slug,
        'current_language': language,
        'current_sort': sort_by,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'books/shop.html', context)


def book_detail_view(request, slug):
    """Book detail page"""
    
    book = get_object_or_404(
        Book.objects.select_related('author', 'category'),
        slug=slug,
        is_active=True
    )
    
    related_books = Book.objects.filter(
        category=book.category,
        is_active=True
    ).exclude(id=book.id).select_related('author')[:4]
    
    author_books = Book.objects.filter(
        author=book.author,
        is_active=True
    ).exclude(id=book.id).select_related('category')[:4]
    
    reviews = book.reviews.filter(
        is_approved=True
    ).select_related('user').order_by('-created_at')
    
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    rating_distribution = {}
    for i in range(1, 6):
        count = reviews.filter(rating=i).count()
        rating_distribution[i] = {
            'count': count,
            'percentage': (count / reviews.count() * 100) if reviews.count() > 0 else 0
        }
    
    user_has_reviewed = False
    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(book=book, user=request.user).first()
        user_has_reviewed = user_review is not None

    in_wishlist = False
    if request.user.is_authenticated:
        try:
            from accounts.models import Wishlist
            in_wishlist = Wishlist.objects.filter(user=request.user, book=book).exists()
        except:
            pass

    context = {
        'book': book,
        'related_books': related_books,
        'author_books': author_books,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'review_count': reviews.count(),
        'rating_distribution': rating_distribution,
        'user_has_reviewed': user_has_reviewed,
        'user_review': user_review,
        'in_wishlist': in_wishlist,
    }
    return render(request, 'books/book_detail.html', context)


def category_detail_view(request, slug):
    """Category page with all books in that category"""
    
    category = get_object_or_404(Category, slug=slug, is_active=True)
    
    books = Book.objects.filter(
        category=category,
        is_active=True
    ).select_related('author')

    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        books = books.order_by('price')
    elif sort_by == 'price_high':
        books = books.order_by('-price')
    elif sort_by == 'newest':
        books = books.order_by('-created_at')
    elif sort_by == 'name_asc':
        books = books.order_by('title')
    elif sort_by == 'name_desc':
        books = books.order_by('-title')

    paginator = Paginator(books, 12)
    page = request.GET.get('page')
    
    try:
        books = paginator.page(page)
    except PageNotAnInteger:
        books = paginator.page(1)
    except EmptyPage:
        books = paginator.page(paginator.num_pages)

    context = {
        'category': category,
        'books': books,
        'current_sort': sort_by,
    }
    return render(request, 'books/category_detail.html', context)


def author_detail_view(request, slug):
    """Author page with all books by that author"""
    
    author = get_object_or_404(Author, slug=slug)
    
    books = Book.objects.filter(
        author=author,
        is_active=True
    ).select_related('category')

    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        books = books.order_by('price')
    elif sort_by == 'price_high':
        books = books.order_by('-price')
    elif sort_by == 'newest':
        books = books.order_by('-created_at')
    elif sort_by == 'name_asc':
        books = books.order_by('title')

    paginator = Paginator(books, 12)
    page = request.GET.get('page')
    
    try:
        books = paginator.page(page)
    except PageNotAnInteger:
        books = paginator.page(1)
    except EmptyPage:
        books = paginator.page(paginator.num_pages)

    context = {
        'author': author,
        'books': books,
        'current_sort': sort_by,
        'book_count': author.books.filter(is_active=True).count(),
    }
    return render(request, 'books/author_detail.html', context)


def search_view(request):
    """Search results page"""
    
    query = request.GET.get('q', '').strip()
    books = Book.objects.none()
    
    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__name__icontains=query) |
            Q(category__name__icontains=query) |
            Q(description__icontains=query) |
            Q(isbn__icontains=query) |
            Q(publisher__icontains=query),
            is_active=True
        ).select_related('author', 'category').distinct()

    sort_by = request.GET.get('sort', 'relevance')
    if sort_by == 'price_low':
        books = books.order_by('price')
    elif sort_by == 'price_high':
        books = books.order_by('-price')
    elif sort_by == 'newest':
        books = books.order_by('-created_at')
    elif sort_by == 'name_asc':
        books = books.order_by('title')

    paginator = Paginator(books, 12)
    page = request.GET.get('page')
    
    try:
        books = paginator.page(page)
    except PageNotAnInteger:
        books = paginator.page(1)
    except EmptyPage:
        books = paginator.page(paginator.num_pages)

    context = {
        'books': books,
        'query': query,
        'result_count': paginator.count,
        'current_sort': sort_by,
    }
    return render(request, 'books/search_results.html', context)


@login_required
@require_POST
def add_review(request, book_id):
    """Add or update a book review"""
    
    book = get_object_or_404(Book, id=book_id, is_active=True)
    
    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '').strip()
    
    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            raise ValueError
    except (TypeError, ValueError):
        messages.error(request, 'Please select a valid rating (1-5).')
        return redirect('books:book_detail', slug=book.slug)
    
    if not comment:
        messages.error(request, 'Please write a review comment.')
        return redirect('books:book_detail', slug=book.slug)
    
    if len(comment) < 10:
        messages.error(request, 'Review must be at least 10 characters long.')
        return redirect('books:book_detail', slug=book.slug)

    review, created = Review.objects.update_or_create(
        book=book,
        user=request.user,
        defaults={
            'rating': rating,
            'comment': comment,
            'is_approved': True
        }
    )
    
    if created:
        messages.success(request, 'Your review has been submitted successfully!')
    else:
        messages.success(request, 'Your review has been updated successfully!')
    
    return redirect('books:book_detail', slug=book.slug)


@login_required
@require_POST
def delete_review(request, review_id):
    """Delete user's own review"""
    
    review = get_object_or_404(Review, id=review_id, user=request.user)
    book_slug = review.book.slug
    review.delete()
    
    messages.success(request, 'Your review has been deleted.')
    return redirect('books:book_detail', slug=book_slug)


def categories_list_view(request):
    """List all categories"""
    
    categories = Category.objects.filter(
        is_active=True
    ).annotate(
        book_count=Count('books', filter=Q(books__is_active=True))
    ).order_by('name')

    context = {
        'categories': categories,
    }
    return render(request, 'books/categories_list.html', context)


def authors_list_view(request):
    """List all authors"""
    
    authors = Author.objects.annotate(
        book_count=Count('books', filter=Q(books__is_active=True))
    ).filter(book_count__gt=0).order_by('name')

    paginator = Paginator(authors, 24)
    page = request.GET.get('page')
    
    try:
        authors = paginator.page(page)
    except PageNotAnInteger:
        authors = paginator.page(1)
    except EmptyPage:
        authors = paginator.page(paginator.num_pages)

    context = {
        'authors': authors,
    }
    return render(request, 'books/authors_list.html', context)


def quick_view(request, book_id):
    """Quick view modal data (AJAX)"""
    
    book = get_object_or_404(Book, id=book_id, is_active=True)
    
    data = {
        'id': book.id,
        'title': book.title,
        'author': book.author.name,
        'category': book.category.name,
        'price': str(book.price),
        'discount_price': str(book.discount_price) if book.discount_price else None,
        'discount_percentage': book.discount_percentage,
        'description': book.description[:300] + '...' if len(book.description) > 300 else book.description,
        'image': book.image.url if book.image else None,
        'stock': book.stock,
        'in_stock': book.stock > 0,
        'url': book.get_absolute_url(),
    }
    
    return JsonResponse(data)


def about_view(request):
    """About us page"""
    return render(request, 'books/about.html')


def contact_view(request):
    """Contact page"""
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('books:contact')
    
    return render(request, 'books/contact.html')


def faq_view(request):
    """FAQ page"""
    return render(request, 'books/faq.html')


def privacy_policy_view(request):
    """Privacy policy page"""
    return render(request, 'books/privacy_policy.html')


def terms_view(request):
    """Terms and conditions page"""
    return render(request, 'books/terms.html')

def shop(request):
    books = Book.objects.all()
    return render(request, 'shop.html', {'books': books})