# collaborative_model.py

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from db_connection import db

class CollaborativeFilteringModel:
    def __init__(self):
        # Load purchase product data
        data = list(db.purchase_history.find({}, {'_id': 0, 'user_id': 1, 'product_id': 1, 'rating': 1}))
        self.df = pd.DataFrame(data)

        if self.df.empty:
            raise ValueError("No purchase data found in database.")

        self.user_item_matrix = self.df.pivot_table(index='user_id', columns='product_id', values='rating').fillna(0)
        self.user_similarity = cosine_similarity(self.user_item_matrix)
        self.user_indices = list(self.user_item_matrix.index)

    def recommend_for_user(self, user_id, top_k=10):
        if user_id not in self.user_item_matrix.index:
            return []  # Cold start case
        
        # Get index of target users 
        target_idx = self.user_item_matrix.index.get_loc(user_id)
        similarity_scores = self.user_similarity[target_idx]

        # Get user ratings
        user_ratings = self.user_item_matrix.loc[user_id]
        unrated_products = user_ratings[user_ratings == 0].index

        predicted_scores = {}
        print("colab before")
        for product in unrated_products:
            weighted_sum = 0
            sim_total = 0
            for idx, sim_score in enumerate(similarity_scores):
                if idx == target_idx:
                    continue
                other_user_id = self.user_indices[idx]
                rating = self.user_item_matrix.loc[other_user_id, product]
                if rating > 0:
                    weighted_sum += sim_score * rating
                    sim_total += sim_score
            if sim_total > 0:
                predicted_scores[product] = weighted_sum / sim_total

        # Top N recommended product_ids
        top_product_ids = sorted(predicted_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        product_ids = [prod_id for prod_id, _ in top_product_ids]

        # Get product details from DB
        if not product_ids:
            return []
        print("colab after")
        products = list(db.product.find({"product_id": {"$in": product_ids}}, {'_id': 0}))
        # Maintain same order as predicted ranking
        product_dict = {p['product_id']: p for p in products}
        ordered_recommendations = [product_dict[pid] for pid in product_ids if pid in product_dict]
       

        return ordered_recommendations
