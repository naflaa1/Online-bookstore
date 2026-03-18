from django.core.management.base import BaseCommand
from books.models import Category

class Command(BaseCommand):
    help = 'Add a new category'

    def add_arguments(self, parser):
        parser.add_argument('name', type=str, help='Name of the category')
        parser.add_argument('--description', type=str, default='', help='Description of the category')

    def handle(self, *args, **options):
        name = options['name']
        description = options['description']
        category, created = Category.objects.get_or_create(
            name=name,
            defaults={'description': description}
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Successfully created category "{name}"'))
        else:
            self.stdout.write(self.style.WARNING(f'Category "{name}" already exists'))
