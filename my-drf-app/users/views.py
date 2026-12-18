import jwt
from datetime import datetime, timedelta, timezone
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from .models import CustomUser


def generate_tokens(user):
    now = datetime.now(timezone.utc)
    access_payload = {
        'user_id': user.id,
        'email': user.email,
        'role': user.role,
        'type': 'access',
        'exp': now + timedelta(minutes=15),
    }
    refresh_payload = {
        'user_id': user.id,
        'type': 'refresh',
        'exp': now + timedelta(days=7),
    }

    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm='HS256')

    user.refresh_token = refresh_token
    user.save()

    return {'access': access_token, 'refresh': refresh_token}

class RegisterView(APIView):
    permission_classes = [AllowAny]  # Signup sabke liye open rahega

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')
        phone = request.data.get('phone', '')
        role = request.data.get('role', 'user')

        if not username or not email or not password:
            return Response(
                {'error': 'username, email aur password zaroori hai'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if CustomUser.objects.filter(email=email).exists():
            return Response({'error': 'Email existed'}, status=status.HTTP_400_BAD_REQUEST)

        if CustomUser.objects.filter(username=username).exists():
            return Response({'error': 'Username existed'}, status=status.HTTP_400_BAD_REQUEST)

        user = CustomUser.objects.create(
            username=username,
            email=email,
            password=make_password(password),  # Password ko hash karke save karega
            phone=phone,
            role=role,
        )
        tokens = generate_tokens(user)
        return Response({
            'message': 'User registered successfully',
            **tokens,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'phone': user.phone,
                'role': user.role,
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        user = CustomUser.objects.filter(email=email).first()
        if not user or not check_password(password, user.password):
            return Response({'error': 'Galat email ya password'}, status=status.HTTP_401_UNAUTHORIZED)

        tokens = generate_tokens(user) 

        return Response({
            **tokens,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
            }
        })


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({'error': 'Refresh token zaroori hai'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return Response({'error': 'Refresh token expire ho gaya hai'}, status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidTokenError:
            return Response({'error': 'Invalid refresh token'}, status=status.HTTP_401_UNAUTHORIZED)

        if payload.get('type') != 'refresh':
            return Response({'error': 'Galat token type'}, status=status.HTTP_401_UNAUTHORIZED)

        user = CustomUser.objects.filter(id=payload.get('user_id')).first()
        # Check karo ki DB mein saved token se match karta hai ya nahi (logout ke baad None hoga!)
        if not user or user.refresh_token != refresh_token:
            return Response({'error': 'Token revoke ho chuka hai, dobara login karo'}, status=status.HTTP_401_UNAUTHORIZED)

        tokens = generate_tokens(user)  # Naya access + naya refresh (Token Rotation!)
        return Response(tokens)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]  # Sirf logged-in user hi logout karega

    def post(self, request):
        request.user.refresh_token = None
        request.user.save()
        return Response({'message': 'Logged out successfully'})