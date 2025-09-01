import pymongo

try:
    client = pymongo.MongoClient('mongodb://localhost:27017', serverSelectionTimeoutMS=3000)
    client.admin.command('ping')
    print("✅ MongoDB connection successful")
    db = client['e-commerce']
except pymongo.errors.ServerSelectionTimeoutError as err:
    print("❌ MongoDB connection failed:", err)
    db = None
