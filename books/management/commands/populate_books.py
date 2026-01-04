"""
Management command to populate the database with books
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Book
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Populate the database with a specified number of books'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=2000000,
            help='Number of books to create (default: 2,000,000)'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=10000,
            help='Number of books to create per batch (default: 10,000)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing books before populating'
        )

    def handle(self, *args, **options):
        count = options['count']
        batch_size = options['batch_size']
        clear = options['clear']

        if clear:
            self.stdout.write('Clearing existing books...')
            Book.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Books cleared!'))

        self.stdout.write(f'Generating {count:,} books in batches of {batch_size:,}...')

        categories = [
            'Fiction', 'Non-Fiction', 'Science', 'Technology', 'History',
            'Biography', 'Fantasy', 'Mystery', 'Romance', 'Thriller',
            'Horror', 'Adventure', 'Drama', 'Comedy', 'Poetry'
        ]

        authors = [
            'John Smith', 'Jane Doe', 'Robert Johnson', 'Emily Williams', 'Michael Brown',
            'Sarah Davis', 'David Wilson', 'Lisa Anderson', 'James Taylor', 'Mary Thomas',
            'Christopher Moore', 'Patricia Jackson', 'Daniel White', 'Nancy Harris', 'Matthew Martin',
            'Jennifer Garcia', 'Joseph Martinez', 'Linda Robinson', 'Charles Clark', 'Barbara Rodriguez',
            'Thomas Lewis', 'Susan Lee', 'Paul Walker', 'Karen Hall', 'Mark Allen'
        ]

        base_date = datetime(2015, 1, 1)
        total_created = 0
        batches = (count + batch_size - 1) // batch_size

        for batch_num in range(batches):
            books = []
            books = []
            batch_start = batch_num * batch_size
            batch_end = min(batch_start + batch_size, count)
            current_batch_size = batch_end - batch_start

            for i in range(current_batch_size):
                book_id = batch_start + i + 1
                days_offset = random.randint(0, 3650)  # ~10 years
                pub_date = base_date + timedelta(days=days_offset)

                book = Book(
                    title=f"Book Title {book_id}",
                    author=random.choice(authors),
                    published_date=pub_date.date(),
                    isbn=f"{978000000000 + book_id}",
                    price=round(random.uniform(9.99, 99.99), 2),
                    category=random.choice(categories),
                    is_available=random.choice([True, True, True, False])  # 75% available
                )
                books.append(book)

            # Bulk create the batch
            with transaction.atomic():
                Book.objects.bulk_create(books, batch_size=batch_size)

            total_created += len(books)
            progress = (total_created / count) * 100

            self.stdout.write(
                f'Progress: {total_created:,}/{count:,} ({progress:.1f}%) - '
                f'Batch {batch_num + 1}/{batches}'
            )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {total_created:,} books!')
        )
