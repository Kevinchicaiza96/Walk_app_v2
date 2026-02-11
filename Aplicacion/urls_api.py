from django.urls import path
from . import views_api
from . import views

urlpatterns = [
    # AUTENTICACIÓN
    path('registro/', views_api.RegistroAPIView.as_view(), name='api_registro'),
    path('login/', views_api.LoginAPIView.as_view(), name='api_login'),
    path('login/google/', views_api.GoogleLoginAPIView.as_view(), name='api_login_google'),
    path('logout/', views.logout_usuario, name='api_logout'),

    # RESET PASSWORD
    path('solicitar-reset-password/', views.mostrarLogin3, name='api_solicitar_reset'),
    path('reset-password/<uid>/<token>/', views.mostrarLogin5, name='api_reset_password'),

    # RUTAS - API
    path('rutas/', views_api.RutasAPIView.as_view(), name='api_rutas_lista'),
    path('rutas/<int:ruta_id>/', views_api.RutaDetalleAPIView.as_view(), name='api_ruta_detalle'),
    path('rutas/favoritas/', views_api.MisFavoritasAPIView.as_view(), name='api_mis_favoritas'),
    path('rutas/marcar-favorita/', views_api.RutaFavoritaAPIView.as_view(), name='api_marcar_favorita'),
    path('rutas/destacadas/', views_api.RutasAPIView.as_view(), name='api_rutas_destacadas'),
    path('buscar-rutas/', views.buscar_rutas, name='api_buscar_rutas'),

    # PERFIL Y ACTIVIDAD
    path('perfil/', views_api.PerfilAPIView.as_view(), name='api_perfil'),
    path('actividad-reciente/', views.perfil_usuario, name='api_actividad_reciente'),

    # FEED Y PUBLICACIONES
    path('feed/', views_api.FeedAPIView.as_view(), name='api_feed'),
    path('publicacion/comentar/', views.comunidad_view, name='api_comentar_publicacion'),

    # RESULTADOS DE JUEGOS
    path('guardar-resultado/', views_api.GuardarResultadoAPIView.as_view(), name='api_guardar_resultado'),

    # RANKING Y ESTADÍSTICAS
    path('ranking/', views.api_ranking_completo, name='api_ranking'),
    path('logros-usuario/', views.perfil_usuario, name='api_logros_usuario'),
    path('medallas/', views.perfil_usuario, name='api_medallas'),

    # TRACKING DE RUTAS
    path('iniciar-ruta/<int:ruta_id>/', views.iniciar_ruta, name='api_iniciar_ruta'),
    path('finalizar-ruta/<int:ruta_id>/', views.terminar_ruta, name='api_finalizar_ruta'),
]