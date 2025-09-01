import jwt
from django.conf import settings
from django.http import JsonResponse

class TokenMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        #print("HEADERS:", request.headers)

        # Allow preflight CORS and auth routes to pass
        if request.method == "OPTIONS" or request.path.startswith("/api/auth/"):
            return self.get_response(request)

        auth_header = request.headers.get("Authorization")
        #print("Auth Header:", auth_header)

        if not auth_header or not auth_header.startswith("Bearer "):
            return JsonResponse({"error": "Unauthorized Token"}, status=401)

        token = auth_header.split("Bearer ")[1]
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
            request.user_id = payload.get("user_id")
            #print("✅ Decoded user_id:", request.user_id)
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token expired"}, status=401)
        except jwt.DecodeError:
            return JsonResponse({"error": "Invalid token"}, status=401)
        except Exception as e:
            return JsonResponse({"error": "Unauthorized: Invalid token"}, status=401)

        return self.get_response(request)
