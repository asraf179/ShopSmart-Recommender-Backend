# In core/views/favorite_views.py or similar
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from db_connection import db
from django.conf import settings
import json


@csrf_exempt
@require_POST
def toggle_favorite(request):
    user_id = getattr(request,"user_id",None)
    if not user_id:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        data = json.loads(request.body)
        product_id = data.get("product_id")

        if not product_id:
            return JsonResponse({"error": "Product ID required"}, status=400)

        product = db.product.find_one({"product_id": product_id})

        if not product:
            return JsonResponse({"error": "Product not found"}, status=404)

        if user_id in product.get("favorited_by", []):
            # Remove favorite
            db.product.update_one(
                {"product_id": product_id},
                {"$pull": {"favorited_by": user_id}}
            )
            favorited = False
        else:
            # Add favorite
            db.product.update_one(
                {"product_id": product_id},
                {"$addToSet": {"favorited_by": user_id}}
            )
            favorited = True

        return JsonResponse({"success": True, "favorited": favorited})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@require_GET
def get_favorite_items(request):
    user_id = getattr(request,"user_id",None)
    if not user_id:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        favorites = list(db.product.find(
            {"favorited_by": user_id},
            {"_id": 0}
        ))
        return JsonResponse(favorites, safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
@csrf_exempt
@require_POST
def remove_favourite(request):

    user_id = getattr(request,"user_id",None)
    if not user_id:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        import json
        body = json.loads(request.body)
        product_id = body.get("product_id")
        print(product_id)

        if not product_id:
            return JsonResponse({"error": "Missing product_id"}, status=400)

        result = db.product.update_one(
            {"product_id": product_id},
            {"$pull": {"favourite_user_ids": user_id}}
        )

        if result.modified_count == 0:
            return JsonResponse({"message": "Nothing to remove"}, status=200)

        return JsonResponse({"message": "Favourite removed"}, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
