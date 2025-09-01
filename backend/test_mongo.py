from db_connection import db

# Insert a test product
db.products.insert_one({'name': 'Test Product', 'price': 99.99})

# Print all products
for product in db.products.find():
    print(product)
