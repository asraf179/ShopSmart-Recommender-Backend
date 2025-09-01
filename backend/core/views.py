# views.py
from django.http import JsonResponse
from db_connection import db
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth.hashers import make_password, check_password
from .utils import generate_jwt,generate_user_id
import jwt
from django.conf import settings

def get_products(request):
    if db is None:
        return JsonResponse({'error': 'MongoDB not connected'}, status=500)

    try:
        
        products = list(db.product.find({}, {'_id': 0}))  # Exclude _id if not needed
        return JsonResponse(products, safe=False)
    except Exception as e:
        print("product error")
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt

def get_search_history(request):
    try:
        user_id = getattr(request, "user_id", None)
        #print("call ")

      
        searches = list(db.search_history.find(
            {'user_id': user_id},
            {'_id': 0, 'query': 1}
        ))
        s
        query_list = [entry['query'] for entry in searches]
       # print(query_list)

        return JsonResponse(query_list, safe=False)

    except Exception as e:
        print("product error")
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        print('yes')
        data = json.loads(request.body)
        print(data)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if db.users.find_one({'$or': [{'username': username}, {'email': email}]}):
            return JsonResponse({'error': 'User already exists'}, status=400)

        hashed_password = make_password(password)
        id=generate_user_id()
        db.users.insert_one({
            'user_id':id,
            'username': username,
            'email': email,
            'password': hashed_password
        })
        

        return JsonResponse({'message': 'User registered successfully'})


@csrf_exempt
def login_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        identifier = data.get('identifier')
        password = data.get('password')

        user = db.users.find_one({'$or': [{'username': identifier}, {'email': identifier}]})
        if not user or not check_password(password, user['password']):
            return JsonResponse({'error': 'Invalid credentials'}, status=400)

        token = generate_jwt(str(user['user_id']))
        #AEPSWFPNECKO34PUC7I56ITGXR6Q
        user_info = {
            'id': str(user['_id']),
            'username': user['username'],
            'email': user['email'],
        }

        return JsonResponse({
            'message': 'Login successful',
            'token': token,
            'user': user_info
        })
@csrf_exempt

@csrf_exempt
def verify_token(request):
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    print("Raw Authorization Header:", auth_header)

    if not auth_header.startswith('Bearer '):
        return JsonResponse({'error': 'Token missing or invalid format'}, status=401)

    token = auth_header.split('Bearer ')[-1].strip()
    print("Extracted Token:", token)

    try:
        
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=['HS256'])
        user_id = payload.get('user_id')

        print("Decoded User ID:", user_id)

        return JsonResponse({'valid': True, 'user_id': user_id})

    except jwt.ExpiredSignatureError:
        print("Token expired")
        return JsonResponse({'error': 'Token expired'}, status=401)

    except jwt.InvalidTokenError as e:
        print("Invalid token error:", e)
        return JsonResponse({'error': 'Invalid token'}, status=401)
