from rest_framework import generics
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny

def api_root(request):
    return JsonResponse({
        "message": "Bienvenido a la API v1",
        "endpoints": {
            "register": "/api/v1/register/",
            "login": "/api/v1/token/",
            "refresh": "/api/v1/token/refresh/"
        }
    })
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class VerifyCredentialsView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)

        if user is not None:
            return Response({"message": "Credenciales válidas ✅"}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Credenciales inválidas ❌"}, status=status.HTTP_401_UNAUTHORIZED)
