import secrets
import string
import jwt
from django.conf import settings
from datetime import datetime, timedelta
def generate_user_id(length=27):
    chars = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))



def generate_jwt(user_id):
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() +settings.JWT_EXPIRATION_DELTA,
        'iat': datetime.utcnow()
    }

    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm='HS256')
    return token
