from django.contrib import admin
from django.urls import path, include
from Aplicacion import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render


urlpatterns = [
    path('admin/', admin.site.urls),

    # API
    path('api/', include('Aplicacion.urls_api')),
    
    # INCLUYE LAS URLs DE TU APP AQUÍ ⬇️⬇️⬇️
    path('', include('Aplicacion.urls')),  # <--- AGREGA ESTA LÍNEA

    # WEB
    path('', views.mostrarHome, name='home'),
    path('perfil/', views.profile_view, name='perfil'),
    path('juegos/', views.mostrarJuegos, name='juegos'),
    path('ranking/', views.mostrarRanking, name='ranking'),
    path('registro/', views.registro_usuario, name='registro'),
    path('login/', views.mostrarLogin, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('comunidad/', views.comunidad_view, name='comunidad'),
    path('buscar/', views.buscar_rutas, name='buscar_rutas'),

    # RUTAS ESTÁTICAS
    path('morro/', views.mostrarMorro, name='morro'),
    path('cruces/', views.mostrarCruces, name='cruces'),
    path('torre24/', views.mostrarTorre24, name='torre24'),
    path('mapa_roto/', views.mostrarMapaRoto, name='mapa_roto'),

    # LOGIN ALTERNATIVOS (si los necesitas)
    path('login2/', views.mostrarLogin2, name='login2'),
    path('login3/', views.mostrarLogin3, name='login3'),
    path('login5/', views.mostrarLogin5, name='login5'),
]