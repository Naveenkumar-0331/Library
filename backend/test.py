import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection
cursor = connection.cursor()
cursor.execute("DESCRIBE books_book;")
for row in cursor.fetchall():
    print(row)
