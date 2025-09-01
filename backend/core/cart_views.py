from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from db_connection import db
import json

@csrf_exempt
def save_cart(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        #user_id = data.get('user_id')
        user_id = getattr(request, "user_id", None)
        cart_items = data.get('cartItems')
        print("user_id:",user_id)

        if not user_id or not cart_items:
            return JsonResponse({'error': 'Missing user_id or cartItems'}, status=400)

        db.carts.update_one(
            {'user_id': user_id},
            {'$set': {'cartItems': cart_items}},
            upsert=True
        )
        return JsonResponse({'message': 'Cart saved successfully'})
    print("yes")

@csrf_exempt
def get_cart(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        #user_id = data.get('user_id')
        user_id = getattr(request, "user_id", None)

        cart = db.carts.find_one({'user_id': user_id}, {'_id': 0})
        if cart:
            return JsonResponse(cart)
        else:
            return JsonResponse({'cartItems': []})
@csrf_exempt
def remove_from_cart(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    user_id = getattr(request, "user_id", None)
    if not user_id:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    data = json.loads(request.body)
    product_id = data.get('product_id')
    
    if not product_id:
        return JsonResponse({'error': 'Product ID required'}, status=400)
    
    cart = db.carts.find_one({'user_id': user_id})
    if not cart:
        return JsonResponse({'error': 'Cart not found'}, status=404)
    
    new_items = [item for item in cart['items'] if item['product_id'] != product_id]
    db.carts.update_one({'user_id': user_id}, {'$set': {'items': new_items}})
    
    return JsonResponse({'message': 'Product removed from cart'})