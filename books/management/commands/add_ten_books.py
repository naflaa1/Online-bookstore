from django.core.management.base import BaseCommand
from django.utils.text import slugify
from books.models import Author, Book, Category

class Command(BaseCommand):
    help = 'Add 10 sample books with details'

    def handle(self, *args, **options):
        category, created = Category.objects.get_or_create(name='New Arrivals', defaults={'is_active': True})
        author, created = Author.objects.get_or_create(name='Popular Author', defaults={'bio': 'Bestselling author'})

        books_data = [
            {'title': 'Book 1 - The Magic Tree', 'price': 15.99, 'stock': 100, 'language': 'English', 'image': 'books/item-image1.jpg'},
            {'title': 'Book 2 - Ocean Secrets', 'price': 22.50, 'stock': 75, 'language': 'English', 'image': 'books/item-image2.jpg'},
            {'title': 'Book 3 - Space Explorer', 'price': 18.75, 'stock': 120, 'language': 'English', 'image': 'books/item-image3.jpg'},
            {'title': 'Book 4 - Jungle Mystery', 'price': 19.99, 'stock': 90, 'language': 'English', 'image': 'books/item-image4.jpg'},
            {'title': 'Book 5 - Time Traveler', 'price': 25.00, 'stock': 60, 'language': 'English', 'image': 'books/item-image5.jpg'},
            {'title': 'Book 6 - Fairy Tales', 'price': 12.99, 'stock': 150, 'language': 'English', 'image': 'books/item-image6.jpg'},
            {'title': 'Book 7 - Robot Friends', 'price': 21.50, 'stock': 80, 'language': 'English', 'image': 'books/item-image7.jpg'},
            {'title': 'Book 8 - Dinosaur World', 'price': 17.25, 'stock': 110, 'language': 'English', 'image': 'books/item-image8.jpg'},
            {'title': 'Book 9 - Princess Adventure', 'price': 14.99, 'stock': 95, 'language': 'English', 'image': 'books/item-image9.jpg'},
            {'title': 'Book 10 - Super Heroes', 'price': 20.00, 'stock': 85, 'language': 'English', 'image': 'books/item-image10.jpg'},
        ]

        for data in books_data:
            slug = slugify(data['title'])
            book, created = Book.objects.get_or_create(
                slug=slug,
                defaults={
                    'title': data['title'],
                    'author': author,
                    'category': category,
                    'description': f'Exciting story about {data["title"].lower()}. Perfect for readers.',
                    'price': str(data['price']),
                    'stock': data['stock'],
                    'language': data['language'],
                    'image': data['image'],
                    'is_active': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created {book.title}'))
            else:
                self.stdout.write(self.style.WARNING(f'Skipped {book.title} (already exists)'))

        self.stdout.write(self.style.SUCCESS('Successfully added 10 books!'))
