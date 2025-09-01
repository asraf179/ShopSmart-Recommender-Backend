import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db_connection import db
import numpy as np

class SearchResultModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.df = self.load_data()
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df['combined_data'])

    def load_data(self):
        products = list(db.product.find({}, {'_id': 0}))
        df = pd.DataFrame(products)

       
        df['product_name'] = df.get('product_name', '').fillna('')
        df['about_product'] = df.get('about_product', '').fillna('')

       
        df['combined_data'] = df['product_name'] + ' ' + df['about_product']

        
        df = df.replace({np.nan: None})

        return df

    def search_result(self, query, similarity_threshold=0.0, top_k=20):
        if not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])
        similarity = cosine_similarity(query_vector, self.tfidf_matrix)[0]

        
        indices_above_threshold = [i for i, score in enumerate(similarity) if score >= similarity_threshold]

        
        sorted_indices = sorted(indices_above_threshold, key=lambda i: similarity[i], reverse=True)

        
        final_indices = sorted_indices[:top_k]
        result_df = self.df.iloc[final_indices].replace({np.nan: None})
        
        return result_df.to_dict(orient='records')
