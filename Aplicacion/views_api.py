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
# Local - MODELOS ACTUALIZADOS
# =========================
from .models import (
    Ruta,
    RutaFavorita,  # CAMBIO: UserRutaFavorita -> RutaFavorita
    Recorrido,  # CAMBIO: Walk -> Recorrido
    Estadistica,  # CAMBIO: UserProfile -> Estadistica
    # HistorialJuegoTrivia,  # TODO: Agregar si se necesita
    Experiencia,  # CAMBIO: Publicacion -> Experiencia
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
        # CAMBIO: UserProfile -> Estadistica
        estadisticas, _ = Estadistica.objects.get_or_create(usuario=request.user)

        return Response(
            {
                "username": request.user.username,
                "email": request.user.email,
                "total_puntos": request.user.puntos_totales,  # Ahora en Usuario
                "puntos_semanales": request.user.puntos_totales,  # Temporal
                "puntos_mensuales": request.user.puntos_totales,  # Temporal
                "distancia_total_km": round(estadisticas.total_distancia_km, 2),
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
        rutas = Ruta.objects.filter(activa=True)

        if dificultad := request.GET.get("dificultad"):
            rutas = rutas.filter(dificultad__iexact=dificultad)

        if buscar := request.GET.get("buscar"):
            # CAMBIO: nombre_ruta -> nombre
            rutas = rutas.filter(
                Q(nombre__icontains=buscar)
                | Q(descripcion__icontains=buscar)
            )

        if ubicacion := request.GET.get("ubicacion"):
            rutas = rutas.filter(ubicacion__icontains=ubicacion)

        if distancia := request.GET.get("distancia_max"):
            try:
                # CAMBIO: longitud -> distancia_km
                rutas = rutas.filter(distancia_km__lte=float(distancia))
            except ValueError:
                pass

        orden = request.GET.get("orden", "nombre")
        # CAMBIO: vistas -> veces_completada, nombre_ruta -> nombre
        rutas = rutas.order_by("-veces_completada" if orden == "popularidad" else "nombre")

        # Convertir a diccionarios
        rutas_data = []
        for ruta in rutas:
            rutas_data.append({
                'id': ruta.id,
                'nombre': ruta.nombre,
                'descripcion': ruta.descripcion or '',
                'imagen': ruta.imagen_portada.url if ruta.imagen_portada else None,
                'distancia_km': float(ruta.distancia_km),
                'dificultad': ruta.dificultad,
                'dificultad_display': ruta.get_dificultad_display(),
                'tiempo_estimado_horas': float(ruta.tiempo_estimado_horas) if ruta.tiempo_estimado_horas else None,
                'ubicacion': ruta.ubicacion or '',
                'provincia': ruta.provincia or '',
                'veces_completada': ruta.veces_completada,
                'coordenadas': ruta.coordenadas_ruta or [],
                'punto_inicio': {
                    'lat': float(ruta.lat_inicio) if ruta.lat_inicio else None,
                    'lng': float(ruta.lng_inicio) if ruta.lng_inicio else None
                } if ruta.lat_inicio and ruta.lng_inicio else None,
                'punto_fin': {
                    'lat': float(ruta.lat_fin) if ruta.lat_fin else None,
                    'lng': float(ruta.lng_fin) if ruta.lng_fin else None
                } if ruta.lat_fin and ruta.lng_fin else None,
            })

        return Response(
            {
                "status": "ok",
                "total": rutas.count(),
                "rutas": rutas_data,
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
        # CAMBIO: incrementar veces_completada en lugar de vistas
        ruta.veces_completada += 1
        ruta.save(update_fields=["veces_completada"])

        es_favorita = (
            request.user.is_authenticated
            # CAMBIO: UserRutaFavorita -> RutaFavorita
            and RutaFavorita.objects.filter(
                usuario=request.user, ruta=ruta
            ).exists()
        )

        data = {
            'id': ruta.id,
            'nombre': ruta.nombre,
            'descripcion': ruta.descripcion or '',
            'imagen': ruta.imagen_portada.url if ruta.imagen_portada else None,
            'distancia_km': float(ruta.distancia_km),
            'dificultad': ruta.dificultad,
            'dificultad_display': ruta.get_dificultad_display(),
            'tiempo_estimado_horas': float(ruta.tiempo_estimado_horas) if ruta.tiempo_estimado_horas else None,
            'ubicacion': ruta.ubicacion or '',
            'provincia': ruta.provincia or '',
            'elevacion_metros': ruta.desnivel_metros,
            'altitud_maxima': ruta.altitud_maxima,
            'puntos_interes': ruta.puntos_interes or '',
            'recomendaciones': ruta.recomendaciones or '',
            'mejor_epoca': ruta.mejor_epoca or '',
            'veces_completada': ruta.veces_completada,
            'calificacion_promedio': float(ruta.calificacion_promedio) if ruta.calificacion_promedio else 0,
            'coordenadas': ruta.coordenadas_ruta or [],
            'punto_inicio': {
                'lat': float(ruta.lat_inicio) if ruta.lat_inicio else None,
                'lng': float(ruta.lng_inicio) if ruta.lng_inicio else None
            } if ruta.lat_inicio and ruta.lng_inicio else None,
            'punto_fin': {
                'lat': float(ruta.lat_fin) if ruta.lat_fin else None,
                'lng': float(ruta.lng_fin) if ruta.lng_fin else None
            } if ruta.lat_fin and ruta.lng_fin else None,
            'es_favorita': es_favorita,
        }

        return Response({"status": "ok", "ruta": data})


# =====================================================
# FAVORITAS
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class RutaFavoritaAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ruta = get_object_or_404(Ruta, id=request.data.get("ruta_id"))
        # CAMBIO: UserRutaFavorita -> RutaFavorita
        RutaFavorita.objects.get_or_create(
            usuario=request.user, ruta=ruta
        )
        return Response({"success": True, "es_favorita": True})

    def delete(self, request):
        ruta = get_object_or_404(Ruta, id=request.data.get("ruta_id"))
        # CAMBIO: UserRutaFavorita -> RutaFavorita
        RutaFavorita.objects.filter(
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
        # CAMBIO: UserRutaFavorita -> RutaFavorita
        favoritas = RutaFavorita.objects.filter(
            usuario=request.user
        ).select_related("ruta")

        rutas = []
        for fav in favoritas:
            ruta = fav.ruta
            rutas.append({
                'id': ruta.id,
                'nombre': ruta.nombre,
                'descripcion': ruta.descripcion or '',
                'imagen': ruta.imagen_portada.url if ruta.imagen_portada else None,
                'distancia_km': float(ruta.distancia_km),
                'dificultad': ruta.dificultad,
                'ubicacion': ruta.ubicacion or '',
                'es_favorita': True,
            })

        return Response(
            {"status": "ok", "total": len(rutas), "rutas": rutas}
        )


# =====================================================
# FEED (EXPERIENCIAS)
# =====================================================
class FeedAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # CAMBIO: Publicacion -> Experiencia
        experiencias = (
            Experiencia.objects
            .filter(publicado=True)
            .select_related("usuario", "ruta")
            .prefetch_related("comentarios")
            .order_by("-fecha_publicacion")
        )

        data = []
        for exp in experiencias:
            data.append(
                {
                    "id": exp.id,
                    "usuario": exp.usuario.username,
                    "titulo": exp.titulo,  # NUEVO campo
                    "contenido": exp.contenido,  # CAMBIO: texto -> contenido
                    "imagen": exp.imagen.url if exp.imagen else None,
                    "fecha": exp.fecha_publicacion,
                    "likes": exp.likes,
                    "vistas": exp.vistas,
                    "ruta": (
                        {
                            "id": exp.ruta.id,
                            "nombre": exp.ruta.nombre,  # CAMBIO: nombre_ruta -> nombre
                        }
                        if exp.ruta
                        else None
                    ),
                    "comentarios": [
                        {
                            "usuario": c.usuario.username,
                            "contenido": c.contenido,  # CAMBIO: texto -> contenido
                            "fecha": c.fecha_comentario,  # CAMBIO: fecha -> fecha_comentario
                            "likes": c.likes,
                        }
                        for c in exp.comentarios.all()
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
        # TODO: Implementar cuando se agregue modelo HistorialJuegoTrivia
        return Response(
            {
                "message": "Funcionalidad de trivia pendiente de implementación",
                "puntos": 0,
            },
            status=501  # Not Implemented
        )
        
        # Código original comentado:
        # categoria = request.data.get("categoria")
        #
        # if not categoria:
        #     return Response({"error": "Categoría requerida"}, status=400)
        #
        # juego = HistorialJuegoTrivia.objects.create(
        #     usuario=request.user,
        #     categoria=categoria,
        #     respuestas_correctas=request.data.get("respuestas_correctas", 0),
        #     respuestas_incorrectas=request.data.get("respuestas_incorrectas", 0),
        #     duracion_segundos=request.data.get("duracion_segundos", 0),
        # )
        #
        # return Response(
        #     {
        #         "id": juego.id,
        #         "puntos": juego.puntos,
        #         "calificacion": juego.calificacion,
        #         "porcentaje": juego.porcentaje_acierto,
        #     }
        # )


# =====================================================
# MIS RECORRIDOS
# =====================================================
@method_decorator(csrf_exempt, name="dispatch")
class MisRecorridosAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # CAMBIO: Walk -> Recorrido
        recorridos = Recorrido.objects.filter(
            usuario=request.user
        ).select_related('ruta').order_by('-fecha_inicio')

        data = []
        for rec in recorridos:
            data.append({
                'id': rec.id,
                'titulo': rec.titulo,
                'ubicacion': rec.ubicacion,
                'fecha_inicio': rec.fecha_inicio,
                'fecha_fin': rec.fecha_fin,
                'distancia_km': float(rec.distancia_km),
                'duracion_segundos': rec.duracion_segundos,
                'puntos_obtenidos': rec.puntos_obtenidos,
                'estado': rec.estado,
                'ruta': {
                    'id': rec.ruta.id,
                    'nombre': rec.ruta.nombre,
                } if rec.ruta else None,
            })

        return Response({
            'status': 'ok',
            'total': len(data),
            'recorridos': data,
        })