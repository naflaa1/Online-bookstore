from django.core.management.base import BaseCommand
from blog.models import Testimonial


class Command(BaseCommand):
    help = 'Create a testimonial entry.'

    def add_arguments(self, parser):
        parser.add_argument('name', type=str, help='Name of the person giving the testimonial')
        parser.add_argument('content', type=str, help='Testimonial content')
        parser.add_argument('--rating', type=int, default=5, help='Rating (1-5)')
        parser.add_argument('--image', type=str, help='Optional image path (relative to MEDIA_ROOT)')
        parser.add_argument('--active', action='store_true', help='Set the testimonial as active')

    def handle(self, *args, **options):
        name = options['name']
        content = options['content']
        rating = options['rating']
        image_path = options.get('image')
        is_active = options.get('active', False)

        testimonial_data = {
            'content': content,
            'rating': rating,
            'is_active': is_active,
        }
        if image_path:
            testimonial_data['image'] = image_path

        testimonial, created = Testimonial.objects.get_or_create(
            name=name,
            defaults=testimonial_data
        )

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created testimonial for "{name}"'))
        else:
            self.stdout.write(self.style.WARNING(f'Testimonial for "{name}" already exists'))
