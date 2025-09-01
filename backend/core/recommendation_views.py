from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from core.ml.search_result import SearchResultModel  # adjust path as needed
from django.http import JsonResponse
from core.ml.auto_suggestion import AutoSuggestModel
from core.ml.content_based import ContentBasedModel
from core.ml.popularity_model import PopularityBasedModel
from core.ml.collaborative_filtering import CollaborativeFilteringModel
from core.ml.coOccurance import CoOccurrenceCollaborativeModelDB
from datetime import datetime
from db_connection import db
search_model = SearchResultModel()  # load model once on import
import numpy
@csrf_exempt
def product_search(request):
    if request.method == "POST":
        body = json.loads(request.body)
        query = body.get('query')
        user_id=getattr(request,"user_id",None)
        #print("user_id:",user_id)
        #print("query:",query)
        if not user_id:
             return JsonResponse({"error": "Unauthorized"}, status=401)
        if not query:
            return JsonResponse({"error": "Query parameter required"}, status=400)
        
        results = search_model.search_result(query)
        print(results)
        db.search_history.insert_one({
            "user_id": user_id,
            "query": query,
            "timestamp": datetime.utcnow()
        })
        return JsonResponse({"results": results})
    else:
        return JsonResponse({"error": "POST method required"}, status=405)
# core/views.py


suggestion_model = AutoSuggestModel()

@csrf_exempt
def suggest_keywords(request):
    query = request.GET.get('query', '')
    if not query:
        return JsonResponse([], safe=False)
    suggestions = suggestion_model.get_suggestions(query)
    print(suggestions)
    return JsonResponse(suggestions, safe=False)

content_based_model=ContentBasedModel()

@csrf_exempt
def similar_product(request):
    if request.method=="GET":
        user_id=getattr(request,'user_id',None)
        #print(user_id)
        if not user_id:
            return JsonResponse({'error': 'product_ids required'}, status=400)  
        
        similar=content_based_model.recommend_for_user(user_id)
       
        return JsonResponse(similar, safe=False)
    
    return JsonResponse({'error': 'POST request required'}, status=400)

popularity_model=PopularityBasedModel()
@csrf_exempt
def popular_product(request):
    if request.method=="GET":
        try:
            top_n = int(request.GET.get('top_n', 10))
            #print("call success")
            popular_items = popularity_model.get_popular_products(top_n)
            #print(popular_items)
            return JsonResponse(popular_items, safe=False)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
        
collaborative_based_model=CoOccurrenceCollaborativeModelDB()
@csrf_exempt
def collaborative_similar_product(request):
    if request.method == "GET":
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        similar = collaborative_based_model.recommend_for_user(user_id)
        #print(similar)
        return JsonResponse(similar, safe=False)
    
    return JsonResponse({'error': 'GET request required'}, status=400)