from django.http import JsonResponse
from datetime import datetime
from django.views.decorators.csrf import csrf_exempt
import pytz
import json
from bson import ObjectId
from db_connection import db
from datetime import datetime, timedelta
import pytz

@csrf_exempt
def save_viewed_product(request):
    if request.method == "POST":
        try:
            user_id = getattr(request, "user_id", None)
            data = json.loads(request.body)
            product_id = data.get("product_id")

            if not (user_id and product_id):
                return JsonResponse({"error": "user_id or product_id missing"}, status=400)
            print(product_id)
            db.viewed_products.insert_one({
                "user_id": user_id,
                "product_id": product_id,
                "viewed_at": datetime.now(pytz.UTC)
            })

            return JsonResponse({"message": "Product viewed saved"}, status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Only POST allowed"}, status=405)

@csrf_exempt
def get_recently_viewed_products(request):
    try:
        user_id = getattr(request, "user_id", None)

        if not user_id:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        now = datetime.now(pytz.UTC)
        two_days_ago = now - timedelta(days=2)

        # Fetch only recent viewed product_ids
        viewed = db.viewed_products.find(
            {"user_id": user_id, "viewed_at": {"$gte": two_days_ago}},
            {"_id": 0, "product_id": 1}
        )

        product_ids = list({entry["product_id"] for entry in viewed})
        products = list(db.products.find({"product_id": {"$in": product_ids}}))# unique

        return JsonResponse(products, safe=False)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
