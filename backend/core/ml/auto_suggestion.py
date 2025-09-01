# core/ml/auto_suggest_model.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
from db_connection import db 
import os



class AutoSuggestModel:
    def __init__(self):
        #BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # This gives you: core/ml/
        #MODEL_PATH = os.path.join(BASE_DIR, "model", "all-MiniLM-L6-v2")
        self.kw_model = KeyBERT()
        products = list(db.product.find({}, {'_id': 0}))  # Adjust fields as needed
        self.df = pd.DataFrame(products)
        self.df['product_name'] = self.df['product_name'].fillna('')
        #self.suggestions = self._generate_keywords(self.df['product_name'])
        #self.vectorizer = TfidfVectorizer(stop_words='english')
       # self.tfidf_matrix = self.vectorizer.fit_transform(self.suggestions)

    def _generate_keywords(self, product_names,ngram_range,top_n):
       
        results = []
        for name in product_names:
            keywords = self.kw_model.extract_keywords(
                name,
                keyphrase_ngram_range=ngram_range,
                stop_words='english',
                use_maxsum=True,
                nr_candidates=5,
                top_n=top_n
            )
            keyword = keywords[0][0] if keywords else name
            results.append(keyword)
        print("yes")
        return results

    def get_suggestions(self, query, top_k=5):
        query = query.strip().lower()
        if not query:
            return []

        # Dynamically adjust based on word count
        word_count = len(query.split())
        if word_count <= 1:
            ngram_range = (1, 2)
            top_n = 3
        elif word_count <= 3:
            ngram_range = (2, 3)
            top_n = 5
        else:
            ngram_range = (3, 4)
            top_n = 7
        #self.suggestions = self._generate_keywords(self.df['product_name'],ngram_range,top_n)
        self.vectorizer = TfidfVectorizer(stop_words='english')
        print("yes1")
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df['product_name'])
        query_vector = self.vectorizer.transform([query])
        similarity = cosine_similarity(query_vector, self.tfidf_matrix)
        top_indices = similarity[0].argsort()[::-1][:top_k]
        suggest_list= [self.df['product_name'][i] for i in top_indices]
        return self._generate_keywords(suggest_list,ngram_range,top_n)
