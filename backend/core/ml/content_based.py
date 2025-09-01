import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
import re
import numpy as np
import random
from db_connection import db  


class ContentBasedModel:
    def __init__(self):
        products = list(db.product.find({}, {'_id': 0}))
        self.df = pd.DataFrame(products)

        self.df['product_name'] = self.df['product_name'].fillna('')
        self.df['category'] = self.df['category'].fillna('')
        self.df['about_product'] = self.df['about_product'].fillna('')

        
        self.df['combined_text'] = (
            self.df['product_name'] * 2 + " " +
            self.df['category'] * 2 + " " +
            self.df['about_product']
        )

        self.df['processed_text'] = self.df['combined_text'].apply(self.preprocess_text)

        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            sublinear_tf=True,
            ngram_range=(1, 2)
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(self.df['processed_text'])
        self.svd = TruncatedSVD(n_components=100, random_state=42)
        self.reduced_matrix = self.svd.fit_transform(self.tfidf_matrix)

    def preprocess_text(self, text):
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', '', text)
        tokens = text.split()
        tokens = [word for word in tokens if word not in ENGLISH_STOP_WORDS]
        return ' '.join(tokens)

    def get_user_profile_vector(self, product_ids, user_id):
        indices = self.df[self.df['product_id'].isin(product_ids)].index.tolist()
        if not indices:
            return None

        weighted_vectors = []
        weights = []

        for idx in indices:
            row = self.df.iloc[idx]
            vector = self.reduced_matrix[idx]
            weight = 1.0

            favorited_by = row.get('favorited_by', [])
            if isinstance(favorited_by, list) and user_id in favorited_by:
                weight += 2.0 

            try:
                rating = float(row.get('rating', 0))
                weight += rating / 5.0
            except:
                pass

            weighted_vectors.append(vector * weight)
            weights.append(weight)

        if not weighted_vectors:
            return None

        weighted_sum = sum(weighted_vectors)
        total_weight = sum(weights)
        return (weighted_sum / total_weight).reshape(1, -1)

    def get_user_search_vector(self, user_id):
        searches = list(db.search_history.find({'user_id': user_id}))
        queries = [self.preprocess_text(s['query']) for s in searches if 'query' in s]
        if not queries:
            return None
        full_text = ' '.join(queries)
        result = self.vectorizer.transform([full_text])
        reduced = self.svd.transform(result)
        return reduced

    def recommend_for_user(self, user_id, top_k=30):
        purchase_entries = list(db.purchase_history.find({"user_id": user_id}))
        purchased_product_ids = [entry["product_id"] for entry in purchase_entries]

        user_vector = None

        profile_vector = self.get_user_profile_vector(purchased_product_ids, user_id)
        search_vector = self.get_user_search_vector(user_id)

        
        if profile_vector is not None and search_vector is not None:
            user_vector = (0.4 * profile_vector + 0.6 * search_vector)
        elif search_vector is not None:
            user_vector = search_vector
        elif profile_vector is not None:
            user_vector = profile_vector
        else:
            return []

        similarity = cosine_similarity(user_vector, self.reduced_matrix)
        similarity_scores = list(enumerate(similarity[0]))
        sorted_indices = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
        filtered_scores = [idx for idx, score in similarity_scores if score > 0.1]
        top_indices = [idx for idx, score in sorted_indices[:top_k] if score > 0.1]
        if not filtered_scores:
            return []

        selected_indices = random.sample(filtered_scores, min(top_k, len(filtered_scores)))
        recommended = self.df.iloc[selected_indices]
        recommended = recommended[~recommended['product_id'].isin(purchased_product_ids)]
        recommended = recommended.replace({np.nan: None})
        return recommended.to_dict(orient="records")

