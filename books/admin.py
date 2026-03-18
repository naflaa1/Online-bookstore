from django.contrib import admin
from .models import Category, Author, Book, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ['is_active']

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'price', 'stock', 'is_featured', 'is_bestseller', 'is_active']
    list_filter = ['category', 'author', 'is_featured', 'is_bestseller', 'is_active']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'author__name', 'isbn']
    list_editable = ['is_featured', 'is_bestseller', 'is_active']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved']
    list_editable = ['is_approved']