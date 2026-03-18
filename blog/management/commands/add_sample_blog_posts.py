from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from blog.models import BlogCategory, BlogPost


class Command(BaseCommand):
    help = 'Create sample blog categories and posts for development/demo.'

    def handle(self, *args, **options):
        User = get_user_model()
        author = User.objects.filter(is_staff=True).first() or User.objects.first()

        if not author:
            self.stdout.write(self.style.ERROR('No user found. Please create a user before running this command.'))
            return

        category, _ = BlogCategory.objects.get_or_create(
            name='General',
            defaults={'slug': 'general'}
        )

        sample_posts = [
            {
                'title': 'Welcome to the Bookly Blog',
                'excerpt': 'Explore tips, reading guides, and the latest in book news on our blog.',
                'content': 'Welcome to Bookly! We are excited to share reading recommendations, author interviews, and community updates with you. Stay tuned for fresh content each week.',
                'slug': 'welcome-to-bookly-blog',
            },
            {
                'title': 'How to Choose Your Next Great Read',
                'excerpt': 'Find the perfect book with our easy guide for choosing your next read.',
                'content': 'Choosing a new book can be hard. Start by thinking about what you enjoyed in your last read, explore genres, and read reviews to find something that sparks your curiosity.',
                'slug': 'how-to-choose-your-next-great-read',
            },
            {
                'title': 'Top 5 Must-Read Books This Year',
                'excerpt': 'Our curated list of can’t-miss reads for this year.',
                'content': 'From gripping thrillers to heartwarming novels, we’ve picked five books that you should add to your reading list this year.',
                'slug': 'top-5-must-read-books',
            },
        ]

        created = 0
        for post_data in sample_posts:
            post, created_flag = BlogPost.objects.get_or_create(
                slug=post_data['slug'],
                defaults={
                    'title': post_data['title'],
                    'category': category,
                    'author': author,
                    'excerpt': post_data['excerpt'],
                    'content': post_data['content'],
                    'is_published': True,
                }
            )
            if created_flag:
                created += 1

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created {created} sample blog post(s).'))
        else:
            self.stdout.write(self.style.WARNING('Sample blog posts already exist.'))
