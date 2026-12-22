from django.shortcuts import render
from datetime import timedelta

from django.utils import timezone
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token

from .models import User
from .serializers import loginSerializer, SetPinSerializer
from django.contrib.auth import get_user_model
from .serializers import loginSerializer, SetPinSerializer, ChangePinSerializer

User = get_user_model()

MAX_FAILED_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 15

class SetupView(APIView):
  authentication_classes = []
  permission_classes = [AllowAny]

  def post(self, request):
    serializer = loginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
      if User.objects.select_for_update().exists():
        return Response({"detail": "Une autre tentative de connexion est en cours. Veuillez réessayer."}, status=status.HTTP_403_FORBIDDEN)

      user = User.objects.create_user(
        username="admin",
        password=None,
        is_staff=True,
        is_superuser=True,
        is_active=True,
      )
      user.set_pin(serializer.validated_data['pin'])
      token = Token.objects.create(user=user)
    return Response({
        "detail": "Compte administrateur créé avec succès.",
        "token": token.key,}, status=status.HTTP_201_CREATED)

class LoginView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = loginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        #username = serializer.validated_data['username']
        pin = serializer.validated_data['pin']
        with transaction.atomic():
          user = User.objects.select_for_update().filter(username="admin").first()

          if not user or not user.pin_hash:
            return Response({"detail": "Compte non initialisé."}, status=status.HTTP_404_NOT_FOUND)

          if user.is_pin_locked():
            remaining = int((user.pin_locked_until - timezone.now()).total_seconds())
            return Response({"detail": f"Compte temporairement bloqué. Veuillez réessayer dans {remaining} secondes."}, status=status.HTTP_429_TOO_MANY_REQUESTS)

          if not user.check_pin(pin):
            user.pin_failed_attempts += 1

            if user.pin_failed_attempts >= MAX_FAILED_ATTEMPTS:
              user.pin_locked_until = (timezone.now() + timedelta(minutes=LOCK_DURATION_MINUTES))
            user.pin_failed_attempts = 0
            user.save(update_fields=['pin_failed_attempts', 'pin_locked_until'])
            return Response({"detail": "Identifiants incorrects."}, status=status.HTTP_401_UNAUTHORIZED)
          user.reset_pin_attempts()

          token, created = Token.objects.get_or_create(user=user)

        return Response({
          "detail": "Connexion reusie.",
          "token": token.key,
          "user": {
            "username": user.username,
            "is_superuser": user.is_superuser
          }
        })

class LogoutView(APIView):
  permission_classes = [IsAuthenticated]

  def post(self, request):
    request.user.auth_token.delete()
    return Response({"detail": "Déconnexion réussie."}, status=status.HTTP_200_OK)

class ChangePinView(APIView):
  permission_classes = [IsAuthenticated]

  def post(self, request):
    
    serializer = ChangePinSerializer(data = request.data)
    serializer.is_valid(raise_exception=True)

    user = request.user
    data = serializer.validated_data

    if not user.check_pin(data["current_pin"]):
      return Response({"detail":"PIN actuel incorrect."},status=status.HTTP_400_BAD_REQUEST)

    user.set_pin(data["new_pin"])
    #Revoquer les anciens jetons
    Token.objects.filter(user=user).delete()

    #Créer un nouveau jeton pour la session actuelle
    token = Token.objects.create(user=user)

    return Response({
      "detail":"PIN modifié avec succès.",
      "token": token.key
    })
