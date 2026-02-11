# =========================
# Standard library
# =========================
import requests

# =========================
# Django
# =========================
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

# =========================
# Django REST Framework
# =========================
from rest_framework import permissions, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

# =========================
# Third-party
# =========================
from rest_framework_simplejwt.tokens import RefreshToken

# =========================
# Local
# =========================
from .models import (
    Ruta,
    UserRutaFavorita,
    Walk,
    UserProfile,
    HistorialJuegoTrivia,
    Publicacion,
    Comentario,
)
from .utils import account_activation_token

User = get_user_model()


# =====================================================
# REGISTRO
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class RegistroAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        email = request.data.get("email")
        password = request.data.get("password")
        nombre_completo = request.data.get("nombre_completo", "")

        if not all([username, email, password]):
            return Response({"error": "Datos incompletos"}, status=400)

        if User.objects.filter(email=email).exists():
            return Response({"error": "Correo ya registrado"}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({"error": "Nombre de usuario ya existe"}, status=400)

        try:
            validate_password(password)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

        nombres = nombre_completo.split(" ", 1)
        first_name = nombres[0]
        last_name = nombres[1] if len(nombres) > 1 else ""

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_active=True,
        )

        return Response(
            {
                "message": "Usuario registrado exitosamente",
                "username": user.username,
                "email": user.email,
            },
            status=201,
        )


# =====================================================
# LOGIN JWT
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"status": "error", "message": "Username y password requeridos"},
                status=400,
            )

        user = authenticate(username=username, password=password)

        if not user:
            return Response(
                {"status": "error", "message": "Credenciales incorrectas"},
                status=401,
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "status": "ok",
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
                "usuario": {
                    "id": user.id,
                    "username": user.username,
                    "nombreCompleto": user.get_full_name() or user.username,
                    "email": user.email,
                },
            }
        )


# =====================================================
# LOGIN GOOGLE
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class GoogleLoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        id_token = request.data.get("id_token")

        if not id_token:
            return Response({"error": "Token requerido"}, status=400)

        resp = requests.get(
            f"https://oauth2.googleapis.com/tokeninfo?id_token={id_token}",
            timeout=10,
        )

        if resp.status_code != 200:
            return Response({"error": "Token inválido"}, status=400)

        info = resp.json()
        email = info.get("email")
        username = info.get("name", email.split("@")[0])

        user, _ = User.objects.get_or_create(
            email=email,
            defaults={"username": username, "is_active": True},
        )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.username,
                "email": user.email,
            }
        )


# =====================================================
# PERFIL
# =====================================================
class PerfilAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(usuario=request.user)

        return Response(
            {
                "username": request.user.username,
                "email": request.user.email,
                "total_puntos": profile.total_puntos,
                "puntos_semanales": profile.puntos_semanales,
                "puntos_mensuales": profile.puntos_mensuales,
                "distancia_total_km": round(profile.distancia_total_km, 2),
            }
        )


# =====================================================
# PAGINACIÓN
# =====================================================
class RutaPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


# =====================================================
# LISTA DE RUTAS
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class RutasAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        rutas = Ruta.objects.all()

        if dificultad := request.GET.get("dificultad"):
            rutas = rutas.filter(dificultad__iexact=dificultad)

        if buscar := request.GET.get("buscar"):
            rutas = rutas.filter(
                Q(nombre_ruta__icontains=buscar)
                | Q(descripcion__icontains=buscar)
            )

        if ubicacion := request.GET.get("ubicacion"):
            rutas = rutas.filter(ubicacion__icontains=ubicacion)

        if distancia := request.GET.get("distancia_max"):
            try:
                rutas = rutas.filter(longitud__lte=float(distancia))
            except ValueError:
                pass

        orden = request.GET.get("orden", "nombre")
        rutas = rutas.order_by("-vistas" if orden == "popularidad" else "nombre_ruta")

        return Response(
            {
                "status": "ok",
                "total": rutas.count(),
                "rutas": [r.to_dict() for r in rutas],
            }
        )


# =====================================================
# DETALLE RUTA
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class RutaDetalleAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, ruta_id):
        ruta = get_object_or_404(Ruta, id=ruta_id)
        ruta.vistas += 1
        ruta.save(update_fields=["vistas"])

        es_favorita = (
            request.user.is_authenticated
            and UserRutaFavorita.objects.filter(
                usuario=request.user, ruta=ruta
            ).exists()
        )

        data = ruta.to_dict()
        data["es_favorita"] = es_favorita

        return Response({"status": "ok", "ruta": data})


# =====================================================
# FAVORITAS
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class RutaFavoritaAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ruta = get_object_or_404(Ruta, id=request.data.get("ruta_id"))
        UserRutaFavorita.objects.get_or_create(
            usuario=request.user, ruta=ruta
        )
        return Response({"success": True, "es_favorita": True})

    def delete(self, request):
        ruta = get_object_or_404(Ruta, id=request.data.get("ruta_id"))
        UserRutaFavorita.objects.filter(
            usuario=request.user, ruta=ruta
        ).delete()
        return Response({"success": True, "es_favorita": False})


# =====================================================
# MIS FAVORITAS
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class MisFavoritasAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        favoritas = UserRutaFavorita.objects.filter(
            usuario=request.user
        ).select_related("ruta")

        rutas = [fav.ruta.to_dict() for fav in favoritas]
        for r in rutas:
            r["es_favorita"] = True

        return Response(
            {"status": "ok", "total": len(rutas), "rutas": rutas}
        )


# =====================================================
# FEED
# =====================================================
class FeedAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        publicaciones = (
            Publicacion.objects
            .select_related("usuario", "ruta")
            .prefetch_related("comentarios")
            .order_by("-fecha_publicacion")
        )

        data = []
        for p in publicaciones:
            data.append(
                {
                    "id": p.id,
                    "usuario": p.usuario.username,
                    "texto": p.texto,
                    "imagen": p.imagen.url if p.imagen else None,
                    "fecha": p.fecha_publicacion,
                    "ruta": (
                        {
                            "id": p.ruta.id,
                            "nombre": p.ruta.nombre_ruta,
                        }
                        if p.ruta
                        else None
                    ),
                    "comentarios": [
                        {
                            "usuario": c.usuario.username,
                            "texto": c.texto,
                            "fecha": c.fecha,
                        }
                        for c in p.comentarios.all()
                    ],
                }
            )

        return Response(data)


# =====================================================
# GUARDAR RESULTADO JUEGO
# =====================================================
class GuardarResultadoAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        categoria = request.data.get("categoria")

        if not categoria:
            return Response({"error": "Categoría requerida"}, status=400)

        juego = HistorialJuegoTrivia.objects.create(
            usuario=request.user,
            categoria=categoria,
            respuestas_correctas=request.data.get("respuestas_correctas", 0),
            respuestas_incorrectas=request.data.get("respuestas_incorrectas", 0),
            duracion_segundos=request.data.get("duracion_segundos", 0),
        )

        return Response(
            {
                "id": juego.id,
                "puntos": juego.puntos,
                "calificacion": juego.calificacion,
                "porcentaje": juego.porcentaje_acierto,
            }
        )
