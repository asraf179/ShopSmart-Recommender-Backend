from django.urls import path
from .views import register_user, login_user, get_products,verify_token,get_search_history
from .cart_views import save_cart, get_cart
from .recommendation_views import product_search,suggest_keywords,similar_product,popular_product,collaborative_similar_product
from .favourite_views import toggle_favorite,get_favorite_items,remove_favourite
from .product_views import get_recently_viewed_products,save_viewed_product
urlpatterns = [
    path("products/", get_products, name="get_products"),
    path("auth/register/", register_user, name="register"),
    path("auth/login/", login_user, name="login"),
    path("auth/verify_token/",verify_token),
    path("save-cart/", save_cart),
    path("get-cart/", get_cart),
    path("search/",product_search),
    path("suggest/",suggest_keywords),
    path("favourites/toggle/",toggle_favorite),
    path("favourites/",get_favorite_items),
    path("remove-favourite/",remove_favourite),
    path("content_recommend/",similar_product),
    path("popular-products/",popular_product),
    path("search_history/",get_search_history),
    path("viewed-product/save/", save_viewed_product),
    path("viewed-product/recent/", get_recently_viewed_products),
    path("collaborative_similar_product/",collaborative_similar_product)

    
]
