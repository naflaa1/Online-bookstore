from django.core.management.base import BaseCommand
from books.models import Category

class Command(BaseCommand):
    help = 'Update the Kids category with an image and description.'

    def add_arguments(self, parser):
        parser.add_argument('--image', type=str, default='categories/kids.jpg', help='Path to the image file for Kids category')

    def handle(self, *args, **options):
        try:
            category = Category.objects.get(name='Kids')
            category.image = options['image']
            category.description = 'A fun collection of children\'s books for young readers, featuring stories, adventures, and learning experiences.'
            category.save()
            self.stdout.write(self.style.SUCCESS(f'Successfully updated Kids category with image: {options["image"]}'))
        except Category.DoesNotExist:
            self.stdout.write(self.style.ERROR('Kids category does not exist. Run seed_kids_books first.'))
