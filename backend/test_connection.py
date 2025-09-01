from db_connection import db

# Create a test collection and insert a document
db.test_collection.insert_one({"message": "Hello, MongoDB!"})

# Read back the document
result = db.test_collection.find_one({"message": "Hello, MongoDB!"})
print(result)