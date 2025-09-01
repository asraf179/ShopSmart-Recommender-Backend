from db_connection import db  # adjust to your MongoDB connection
import pandas as pd

class CoOccurrenceCollaborativeModelDB:
    def __init__(self):
        self.purchase_collection = db.purchase_history
        self.product_collection = db.product

    def recommend_for_user(self, user_id, top_k=10):
       
        user_purchases = list(self.purchase_collection.find({"user_id": user_id}))
        user_product_ids = set(entry["product_id"] for entry in user_purchases)

        if not user_product_ids:
            return []  # Cold start case

        
        similar_users_cursor = self.purchase_collection.find(
            {"product_id": {"$in": list(user_product_ids)}}
        )
        similar_users = set(entry["user_id"] for entry in similar_users_cursor)

        
        similar_users_purchases = self.purchase_collection.find(
            {"user_id": {"$in": list(similar_users)}}
        )
        similar_users_product_ids = [entry["product_id"] for entry in similar_users_purchases]

       
        recommended_product_ids = list(set(similar_users_product_ids) - user_product_ids)

        if not recommended_product_ids:
            return []

        
        freq_series = pd.Series(similar_users_product_ids)
        freq_ranked = freq_series.value_counts()
        top_product_ids = freq_ranked.index.tolist()[:top_k]

        
        recommended_products = list(self.product_collection.find(
            {"product_id": {"$in": top_product_ids}},
            {"_id": 0}
        ))

        return recommended_products
