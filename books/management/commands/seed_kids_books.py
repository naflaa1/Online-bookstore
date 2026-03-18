from django.core.management.base import BaseCommand
from django.utils.text import slugify

from books.models import Author, Book, Category


class Command(BaseCommand):
    help = 'Seed a Kids category with example English and Malayalam books (with image placeholders).'

    def handle(self, *args, **options):
        category, created = Category.objects.get_or_create(
            name='Kids',
            defaults={
                'description': 'A collection of children\'s books for young readers.',
                'is_active': True,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created category: Kids'))
        else:
            self.stdout.write(self.style.WARNING('Category "Kids" already exists'))

        # Ensure a sample author exists
        author, _ = Author.objects.get_or_create(
            name='Kids Collection',
            defaults={
                'bio': 'A curated collection of books for children.',
            }
        )

        samples = [
            {
                'title': 'The Adventure of Little Explorer',
                'description': 'A cheerful tale of a little explorer who discovers magic in everyday life.',
                'price': '199.00',
                'stock': 10,
                'language': 'English',
                'image': 'books/item-image1.jpg',
            },
            {
                'title': 'മലയാളം മിസ്റ്ററി (Malayalam Mystery)',
                'description': 'ഒരു രസകരമായ കുട്ടികളുടെ കഥ, ഒരു സാഹസിക യാത്രയുടെ അനുഭവങ്ങളുമായി.',
                'price': '249.00',
                'stock': 8,
                'language': 'Malayalam',
                'image': 'books/item-image2.jpg',
            },
        ]

        for data in samples:
            slug = slugify(data['title'])
            book, created = Book.objects.get_or_create(
                slug=slug,
                defaults={
                    'title': data['title'],
                    'author': author,
                    'category': category,
                    'description': data['description'],
                    'price': data['price'],
                    'stock': data['stock'],
                    'language': data['language'],
                    'image': data['image'],
                    'is_active': True,
                },
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f'Created book: {book.title} ({book.language})'))
            else:
                self.stdout.write(self.style.WARNING(f'Book already exists: {book.title}'))
