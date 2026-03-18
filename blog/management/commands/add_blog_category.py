from django.core.management.base import BaseCommand
from blog.models import BlogCategory


class Command(BaseCommand):
    help = 'Create a blog category'

    def add_arguments(self, parser):
        parser.add_argument('name', type=str, help='Name of the blog category')
        parser.add_argument('--slug', type=str, default=None, help='Slug for the category (auto-generated if not provided)')

    def handle(self, *args, **options):
        name = options['name']
        slug = options.get('slug')

        defaults = {}
        if slug:
            defaults['slug'] = slug

        category, created = BlogCategory.objects.get_or_create(name=name, defaults=defaults)

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created blog category "{name}"'))
        else:
            self.stdout.write(self.style.WARNING(f'Blog category "{name}" already exists'))
