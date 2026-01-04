"""
Django management command to update created_at dates for partition testing.
Updates records in batches of 500k using Django ORM.

Usage:
    python manage.py update_dates_for_partitioning
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from books.models import Book
from datetime import datetime


class Command(BaseCommand):
    help = 'Update created_at dates to distribute records across 2022-2025 for partition testing'

    def handle(self, *args, **options):
        batch_size = 500_000
        years = [2022, 2023, 2024, 2025]

        self.stdout.write("=" * 70)
        self.stdout.write(self.style.SUCCESS("UPDATE CREATED_AT DATES FOR PARTITION TESTING"))
        self.stdout.write("=" * 70)

        # Get all books ordered by id
        total_count = Book.objects.count()
        self.stdout.write(f"\n📊 Total records: {total_count:,}")
        self.stdout.write(f"   Batch size: {batch_size:,}\n")

        # Confirm before proceeding
        confirm = input("Continue? (yes/no): ")
        if confirm.lower() != 'yes':
            self.stdout.write(self.style.ERROR("\n❌ Aborted."))
            return

        self.stdout.write(f"\n{'=' * 70}")
        self.stdout.write("🚀 Starting Updates...")
        self.stdout.write(f"{'=' * 70}\n")

        # Process in batches using ID ranges instead of id__in
        for batch_num, year in enumerate(years, 1):
            offset = (batch_num - 1) * batch_size

            self.stdout.write(f"\n[{batch_num}/4] Updating batch {batch_num} to {year}...")
            self.stdout.write(f"   Offset: {offset:,}, Limit: {batch_size:,}")

            # Get the ID range for this batch
            book_ids = Book.objects.order_by('id').values_list('id', flat=True)[offset:offset + batch_size]
            book_ids_list = list(book_ids)

            if not book_ids_list:
                self.stdout.write(self.style.WARNING(f"   ⚠️  No records found for batch {batch_num}"))
                continue

            # Get min and max IDs for this batch
            min_id = book_ids_list[0]
            max_id = book_ids_list[-1]

            # Create timezone-aware datetime using Django's timezone utilities
            created_date = timezone.make_aware(datetime(year, 6, 15, 12, 0, 0))

            # Update using ID range instead of id__in to avoid parameter limit
            updated = Book.objects.filter(id__gte=min_id, id__lte=max_id).update(
                created_at=created_date
            )

            self.stdout.write(
                self.style.SUCCESS(f"   ✓ Updated {updated:,} records (IDs {min_id:,} to {max_id:,}) to {year}")
            )

        # Verify the distribution
        self.stdout.write(f"\n{'=' * 70}")
        self.stdout.write("✅ Verification")
        self.stdout.write(f"{'=' * 70}\n")

        from django.db.models import Count
        from django.db.models.functions import ExtractYear

        distribution = (
            Book.objects
            .annotate(year=ExtractYear('created_at'))
            .values('year')
            .annotate(count=Count('id'))
            .order_by('year')
        )

        self.stdout.write(f"{'Year':<10} {'Records':<15}")
        self.stdout.write("-" * 30)

        total_verified = 0
        for item in distribution:
            year = item['year']
            count = item['count']
            total_verified += count
            self.stdout.write(f"{year:<10} {count:>10,}")

        self.stdout.write(f"\n{'Total':<10} {total_verified:>10,}")
        self.stdout.write(self.style.SUCCESS(f"\n✅ Update completed successfully!\n"))
