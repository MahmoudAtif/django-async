"""
Management command to populate partitioned books with specific created_at dates
Each 500k batch gets a different year (2022, 2023, 2024, 2025, etc.)
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from books.models import PartitionedBook
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Populate partitioned books with 500k per year starting from 2022'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=2000000,
            help='Number of books to create (default: 2,000,000)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing books before populating'
        )

    def handle(self, *args, **options):
        count = options['count']
        clear = options['clear']

        # Temporarily disable auto_now_add to allow manual date setting
        created_at_field = PartitionedBook._meta.get_field('created_at')
        original_auto_now_add = created_at_field.auto_now_add
        created_at_field.auto_now_add = False

        try:
            # Fixed batch size of 500k per year
            batch_size = 500_000
            start_year = 2022

            if clear:
                self.stdout.write('Clearing existing partitioned books...')
                PartitionedBook.objects.all().delete()
                self.stdout.write(self.style.SUCCESS('Partitioned books cleared!'))

            self.stdout.write("=" * 70)
            self.stdout.write(self.style.SUCCESS("POPULATING PARTITIONED BOOKS"))
            self.stdout.write("=" * 70)
            self.stdout.write(f'\nTotal books to create: {count:,}')
            self.stdout.write(f'Batch size (per year): {batch_size:,}')
            self.stdout.write(f'Starting year: {start_year}\n')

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

            base_pub_date = datetime(2015, 1, 1)
            total_created = 0
            num_batches = (count + batch_size - 1) // batch_size

            for batch_num in range(num_batches):
                # Calculate year for this batch (2022, 2023, 2024, 2025, ...)
                current_year = start_year + batch_num

                batch_start = batch_num * batch_size
                batch_end = min(batch_start + batch_size, count)
                current_batch_size = batch_end - batch_start

                self.stdout.write(f"\n[Batch {batch_num + 1}/{num_batches}] Creating {current_batch_size:,} books for year {current_year}...")

                # Create in sub-batches to avoid PostgreSQL parameter limit (65535)
                sub_batch_size = 5000
                num_sub_batches = (current_batch_size + sub_batch_size - 1) // sub_batch_size

                for sub_batch_num in range(num_sub_batches):
                    sub_batch_start = sub_batch_num * sub_batch_size
                    sub_batch_end = min(sub_batch_start + sub_batch_size, current_batch_size)

                    books = []
                    for i in range(sub_batch_start, sub_batch_end):
                        book_id = batch_start + i + 1

                        # Random published_date
                        days_offset = random.randint(0, 3650)
                        pub_date = base_pub_date + timedelta(days=days_offset)

                        # Random created_at within the year
                        random_day = random.randint(0, 364)  # 0-364 days in the year
                        random_hour = random.randint(0, 23)
                        random_minute = random.randint(0, 59)
                        random_second = random.randint(0, 59)

                        created_date = timezone.make_aware(
                            datetime(current_year, 1, 1, random_hour, random_minute, random_second) +
                            timedelta(days=random_day)
                        )

                        book = PartitionedBook(
                            title=f"Partitioned Book {book_id}",
                            author=random.choice(authors),
                            published_date=pub_date.date(),
                            isbn=f"{978000000000 + book_id}",
                            price=round(random.uniform(9.99, 99.99), 2),
                            category=random.choice(categories),
                            is_available=random.choice([True, True, True, False]),  # 75% available
                            created_at=created_date,
                            updated_at=created_date
                        )
                        books.append(book)

                    # Bulk create the sub-batch
                    with transaction.atomic():
                        PartitionedBook.objects.bulk_create(books, batch_size=5000)

                    total_created += len(books)

                    # Progress update every 50k records
                    if (sub_batch_num + 1) % 10 == 0 or sub_batch_num == num_sub_batches - 1:
                        progress = (total_created / count) * 100
                        self.stdout.write(
                            f'   Progress: {total_created:,}/{count:,} ({progress:.1f}%) - '
                            f'Sub-batch {sub_batch_num + 1}/{num_sub_batches}'
                        )

                progress = (total_created / count) * 100
                self.stdout.write(
                    self.style.SUCCESS(
                        f'   ✓ Completed {current_year}: {current_batch_size:,} books created '
                        f'(Total: {total_created:,}/{count:,} - {progress:.1f}%)'
                    )
                )

            self.stdout.write("\n" + "=" * 70)
            self.stdout.write(
                self.style.SUCCESS(f'✅ Successfully created {total_created:,} partitioned books!')
            )

            # Verify distribution
            self.stdout.write("\n" + "=" * 70)
            self.stdout.write("VERIFICATION")
            self.stdout.write("=" * 70 + "\n")

            from django.db.models import Count
            from django.db.models.functions import ExtractYear

            distribution = (
                PartitionedBook.objects
                .annotate(year=ExtractYear('created_at'))
                .values('year')
                .annotate(count=Count('id'))
                .order_by('year')
            )

            self.stdout.write(f"{'Year':<10} {'Records':<15}")
            self.stdout.write("-" * 30)

            for item in distribution:
                year = item['year']
                count_val = item['count']
                self.stdout.write(f"{year:<10} {count_val:>10,}")

            self.stdout.write(f"\n{'Total':<10} {total_created:>10,}")
            self.stdout.write("\n")

        finally:
            # Restore original auto_now_add setting
            created_at_field.auto_now_add = original_auto_now_add
