"""
Script to generate 100 book fixtures
"""
import json
from datetime import datetime, timedelta
import random

categories = ['Fiction', 'Non-Fiction', 'Science', 'Technology', 'History', 'Biography', 'Fantasy', 'Mystery', 'Romance', 'Thriller']
authors = [
    'John Smith', 'Jane Doe', 'Robert Johnson', 'Emily Williams', 'Michael Brown',
    'Sarah Davis', 'David Wilson', 'Lisa Anderson', 'James Taylor', 'Mary Thomas',
    'Christopher Moore', 'Patricia Jackson', 'Daniel White', 'Nancy Harris', 'Matthew Martin'
]

books = []
base_date = datetime(2020, 1, 1)

for i in range(1, 101):
    # Generate a random date in the past 4 years
    days_offset = random.randint(0, 1460)
    pub_date = (base_date + timedelta(days=days_offset)).strftime('%Y-%m-%d')

    book = {
        "model": "books.book",
        "pk": i,
        "fields": {
            "title": f"Book Title {i}",
            "author": random.choice(authors),
            "published_date": pub_date,
            "isbn": f"978{str(i).zfill(10)}",
            "price": f"{random.uniform(9.99, 99.99):.2f}",
            "category": random.choice(categories),
            "is_available": random.choice([True, True, True, False]),  # 75% available
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
    }
    books.append(book)

# Write to fixture file
with open('books/fixtures/books.json', 'w') as f:
    json.dump(books, f, indent=2)

print("Generated 100 book fixtures in books/fixtures/books.json")
