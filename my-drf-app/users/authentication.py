import jwt
from django.conf import settings
from .models import CustomUser
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

class CustomJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token expire ho gaya hai')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')

        user = CustomUser.objects.filter(id=payload.get('user_id')).first()
        if not user:
            raise AuthenticationFailed('User nahi mila')

        return (user, token)