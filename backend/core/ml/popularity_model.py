import pandas as pd
import numpy as np
from db_connection import db 

class PopularityBasedModel:
    def __init__(self):
        self.df = self.load_data()

    def load_data(self):
        products = list(db.product.find({}, {'_id': 0}))  
        df = pd.DataFrame(products)
        df['rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(1)
        df['rating_count'] = pd.to_numeric(df['rating_count'], errors='coerce').fillna(1)  
        return df

    def get_popular_products(self, top_n=10):
        
        self.df['popularity_score'] = self.df['rating'] * (self.df['rating_count'] + 1)
        
        top_products = self.df.sort_values(by='popularity_score', ascending=False).head(top_n)
        
        top_products = top_products.replace({np.nan: None})
        return top_products.to_dict(orient='records')
