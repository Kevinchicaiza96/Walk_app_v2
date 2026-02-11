from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.utils.timezone import now, timedelta
from django.contrib.auth import get_user_model
from django.db.models import F
#---------------------------------------------------
from .models import Publicacion, Comentario
from .models import Ruta
#----------------------------------------------------
from .forms import PublicacionForm, ComentarioForm
from .forms import RegistroUsuarioForms, LoginForm, RutaForm
from .models import UsuarioPersonalizado, UserRutaFavorita, RutaRecorrida
from .utils import account_activation_token
#--------------------------------------------
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

#----------------------------------------------
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.conf import settings
#---------------------------------------------------
# Imports de Django core
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.utils import timezone
from django.core.exceptions import ValidationError

# Imports de Python
import json

# Imports de tus modelos
from .models import HistorialJuegoTrivia, EstadisticasUsuarioTrivia
# import model ranking
from .models import UserProfile, Walk


from geopy.distance import geodesic
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import models 

import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.http import HttpResponse
from django.urls import reverse

# ========== HOME Y SECCIONES GENERALES ==========
def mostrarHome(request):
    rutas = Ruta.objects.all()
    dificultad = request.GET.get('dificultad')
    buscar = request.GET.get('buscar')
    distancia_param = request.GET.get('distancia')

    if dificultad:
        rutas = rutas.filter(dificultad__iexact=dificultad)
    if buscar:
        rutas = rutas.filter(nombre_ruta__icontains=buscar)
    if distancia_param:
        try:
            distancia = float(distancia_param)
            rutas = rutas.filter(longitud__lte=distancia)
        except ValueError:
            pass

    return render(request, 'html/home.html', {'rutas': rutas})

def mostrarComunidad(request):
    return render(request, 'html/comunidad.html')

def mostrarRutas(request):
    return render(request, 'html/rutas.html')

def mostrarJuegos(request):
    return render(request, 'html/juegos/juegos.html')

def mostrarRanking(request):
    return render(request, 'html/ranking.html')

# ========== VISTAS INDIVIDUALES DE RUTAS ==========
def mostrarMorro(request):
    return render(request, 'html/rutas/vista-morro.html')

def mostrarCruces(request):
    return render(request, 'html/rutas/vista-tres-cruces.html')

def mostrarTorre24(request):
    return render(request, 'html/rutas/torre_24.html')

# ========== LOGIN Y PERFIL ==========
@login_required
def profile_view(request):
    return render(request, 'html/perfil.html', {
        'nombre_usuario': request.user,
        'correo_electronico': request.user.email,
        'contraseña': request.user.password,
    })

def mostrarLogin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Por favor ingresa usuario y contraseña.')
            return render(request, 'mi_app_registro/login.html')
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'¡Bienvenido de nuevo, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Nombre de usuario o contraseña incorrectos.')
    
    return render(request, 'mi_app_registro/login.html')

def mostrarLogin2(request):
    return render(request, 'mi_app_registro/mi_perfil.html')

def mostrarLogin3(request):
    return render(request, 'login2/password_reset.html')

def mostrarLogin5(request):
    return render(request, 'login2/password_reset_confirm.html')

# ========== JUEGOS ==========
def mostrarVideogames(request):
    return render(request, 'html/juegos/trivia/index.html')

def mostrarVideogames11(request):
    return render(request, 'html/juegos/trivia/menu.html')

def mostrarVideogames12(request):
    return render(request, 'html/juegos/trivia/juego.html')

def mostrarVideogames13(request):
    return render(request, 'html/juegos/trivia/final.html')

# mapa roto ===============================
def mostrarMapaRoto(request):
    return render(request, 'html/juegos/exploracion/mapa_roto.html')

# ========== REGISTRO DE USUARIO ==========
def registro_usuario(request):
    if request.method == 'POST':
        form = RegistroUsuarioForms(request.POST)
        
        if form.is_valid():
            try:
                username = form.cleaned_data['username']
                email = form.cleaned_data['email']
                password = form.cleaned_data['password1']

                #Verificar si el correo ya existe
                if UsuarioPersonalizado.objects.filter(email=email).exists():
                    messages.error(request, 'El correo ya está registrado. Usa otro diferente.')
                    return render(request, 'mi_app_registro/registro.html', {'form': form})

                # Validar contraseña
                validate_password(password)

                # Crear usuario inactivo
                user = UsuarioPersonalizado.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_active=False
                )

                # Generar token de activación
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = account_activation_token.make_token(user)
                activation_link = f"http://localhost:8000/activar/{uid}/{token}/"

                # Enviar correo
                message = render_to_string('html/correo_activacion.html', {
                    'user': user,
                    'activation_link': activation_link
                })

                email_message = EmailMessage(
                    subject='Activa tu cuenta en Walk App',
                    body=message,
                    to=[email]
                )
                email_message.content_subtype = "html"
                email_message.encoding = "utf-8"
                email_message.send()

                messages.success(request, 'Cuenta creada. Verifica tu correo electrónico para activarla.')
                return redirect('login')

            except Exception as e:
                messages.error(request, f'Error al crear usuario: {str(e)}')

        else:
            print(form.errors)  # depuración
            messages.error(request, 'Revisa los campos del formulario.')
    
    else:
        form = RegistroUsuarioForms()

    return render(request, 'mi_app_registro/registro.html', {'form': form})



# ========== ACTIVAR CUENTA ==========
def activar_cuenta(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = UsuarioPersonalizado.objects.get(pk=uid)
    except:
        user = None

    if user and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, '¡Cuenta activada! Ya puedes iniciar sesión.')
        return redirect('login')
    else:
        messages.error(request, 'El enlace de activación no es válido.')
        return redirect('mi_app_registro/registro')

# ========== LOGIN Y LOGOUT ==========
def login_usuario(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, f'¡Bienvenido de nuevo, {username}!')
                return redirect('home')
            else:
                messages.error(request, 'Nombre de usuario o contraseña incorrectos.')
    else:
        form = LoginForm()
    return render(request, 'mi_app_registro/login.html', {'form': form})

def logout_usuario(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('mi_app_registro/login')

# ========== VISTAS DE ADMINISTRADOR ==========
@staff_member_required
def admin_dashboard(request):
    return render(request, 'admin/admin_dashboard.html')

@staff_member_required
def admin_estadisticas(request):
    User = get_user_model()

    # Usuarios activos últimos 7 días
    last_7_days = [now().date() - timedelta(days=i) for i in range(6, -1, -1)]
    fechas = [d.strftime("%d/%m") for d in last_7_days]
    usuarios_por_dia = [User.objects.filter(last_login__date=dia).count() for dia in last_7_days]

    # Top 5 rutas más vistas
    rutas_top = Ruta.objects.order_by('-vistas')[:5]
    rutas_nombres = [ruta.nombre_ruta for ruta in rutas_top]
    rutas_vistas = [ruta.vistas for ruta in rutas_top]

    context = {
        'fechas': fechas,
        'usuarios_por_dia': usuarios_por_dia,
        'rutas_nombres': rutas_nombres,
        'rutas_vistas': rutas_vistas,
    }
    return render(request, 'admin/admin_estadisticas.html', context)

@staff_member_required
def admin_rutas(request):
    rutas = Ruta.objects.all().order_by('-fecha_creacion')
    return render(request, 'admin/admin_rutas.html', {'rutas': rutas})

@staff_member_required
def admin_reportes(request):
    return render(request, 'admin/admin_reportes.html')

@user_passes_test(lambda u: u.is_superuser)
@login_required
def admin_usuarios(request):
    usuarios = UsuarioPersonalizado.objects.all().order_by('-date_joined') 
    return render(request, 'admin/admin_usuarios.html', {'usuarios': usuarios})

# ========== PERFIL USUARIO ==========

@login_required
def perfil_usuario(request):
    usuario = request.user

    # Rutas recorridas
    rutas_recorridas = RutaRecorrida.objects.filter(usuario=usuario)

    # Total kilómetros y horas
    total_km = sum([r.ruta.longitud for r in rutas_recorridas if r.ruta.longitud])
    total_horas = len(rutas_recorridas) * 3  # Supongamos 3h por ruta

    # Rutas favoritas usando el related_name correcto
    rutas_favoritas = usuario.rutas_favoritas.all()

    context = {
        'usuario': usuario,
        'rutas_recorridas': rutas_recorridas,
        'total_km': total_km,
        'total_horas': total_horas,
        'rutas_favoritas': rutas_favoritas,
    }

    return render(request, 'html/perfil_usuario.html', context)


# ========== CRUD RUTAS ==========
@login_required
def iniciar_ruta(request, ruta_id):
    # Detectar si viene de móvil
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    
    is_mobile = any(x in user_agent for x in ['android', 'iphone', 'ipad', 'ipod', 'windows phone', 'mobile'])
    
    if not is_mobile:
        messages.warning(request, '⚠️ Esta función solo está disponible desde dispositivos móviles.')
        return redirect('detalle_ruta', ruta_id=ruta_id)
    
    ruta = get_object_or_404(Ruta, id=ruta_id)
    walk, created = Walk.objects.get_or_create(
        usuario=request.user,
        titulo=f"Recorrido de {ruta.nombre_ruta}",
        defaults={
            'localizacion': ruta.ubicacion,
            'fecha': timezone.now().date(),
            'distancia_km': 0,
            'duration_horas': 0,
            'puntos_caminata': 0,
            'coordenadas_recorrido': []
        }
    )
    return render(request, 'html/rutas/iniciar_ruta.html', {'ruta': ruta, 'walk_id': walk.id})
@csrf_exempt
@login_required
def guardar_posicion(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        ruta_id = data['ruta_id']
        lat = data['lat']
        lng = data['lng']
        timestamp = timezone.now()
        
        ruta = get_object_or_404(Ruta, id=ruta_id)
        walk, created = Walk.objects.get_or_create(
            usuario=request.user,
            titulo=f"Recorrido de {ruta.nombre_ruta}",
            defaults={'coordenadas_recorrido': []}
        )
        
        # Agregar coordenada al recorrido
        recorrido = walk.coordenadas_recorrido or []
        recorrido.append([lat, lng, timestamp.isoformat()])
        walk.coordenadas_recorrido = recorrido
        walk.save()
        
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'})

@login_required
def terminar_ruta(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    walk = get_object_or_404(Walk, usuario=request.user, titulo=f"Recorrido de {ruta.nombre_ruta}")
    
    # Calcular distancia y tiempo
    recorrido = walk.coordenadas_recorrido or []
    if len(recorrido) > 1:
        total_distance = 0
        start_time = timezone.datetime.fromisoformat(recorrido[0][2])
        end_time = timezone.datetime.fromisoformat(recorrido[-1][2])
        duracion_segundos = (end_time - start_time).total_seconds()
        
        for i in range(1, len(recorrido)):
            prev = (recorrido[i-1][0], recorrido[i-1][1])
            curr = (recorrido[i][0], recorrido[i][1])
            total_distance += geodesic(prev, curr).km
        
        walk.distancia_km = total_distance
        walk.duration_horas = duracion_segundos / 3600
        walk.duracion_segundos = duracion_segundos
        walk.puntos_caminata = int(total_distance * 100)  # 1 km = 100 puntos
        walk.save()
        
        # Actualizar UserProfile
        profile, created = UserProfile.objects.get_or_create(usuario=request.user)
        profile.puntos_mensuales += walk.puntos_caminata
        profile.total_puntos += walk.puntos_caminata
        profile.save()
    
    return redirect('rutas')  # Redirige al Rutas después de terminar

# ===================== Generar qr de ruta =======================
# Agregar estos imports al inicio


# Agregar esta función
def generar_qr_ruta(request, ruta_id):
    """Genera un código QR para compartir la ruta"""
    ruta = get_object_or_404(Ruta, id=ruta_id)
    
    # URL completa de la ruta
    url = request.build_absolute_uri(reverse('detalle_ruta', args=[ruta_id]))
    
    # Generar QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convertir a bytes
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='image/png')
    response['Content-Disposition'] = f'inline; filename="qr_ruta_{ruta.nombre_ruta}.png"'
    return response
# ========== CRUD RUTAS ==========
def lista_rutas(request):
    """Vista para mostrar todas las rutas disponibles"""
    rutas = Ruta.objects.all().order_by('nombre_ruta')
    
    # Filtros opcionales
    dificultad = request.GET.get('dificultad')
    buscar = request.GET.get('buscar')
    
    if dificultad:
        rutas = rutas.filter(dificultad__iexact=dificultad)
    if buscar:
        rutas = rutas.filter(nombre_ruta__icontains=buscar)
    
    return render(request, 'html/rutas.html', {'rutas': rutas})

def detalle_ruta(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    
    # Incrementar el contador de vistas
    ruta.vistas = F('vistas') + 1
    ruta.save(update_fields=['vistas'])
    ruta.refresh_from_db()  # Recargar para obtener el valor actualizado
    
    es_favorita = False
    if request.user.is_authenticated:
        es_favorita = UserRutaFavorita.objects.filter(usuario=request.user, ruta=ruta).exists()
    
    return render(request, 'html/rutas/detalle_ruta.html', {
        'ruta': ruta,
        'es_favorita': es_favorita
    })

def crear_ruta(request):
    if request.method == 'POST':
        form = RutaForm(request.POST, request.FILES)
        if form.is_valid():
            ruta = form.save(commit=False)
            ruta.creada_por = request.user
            ruta.save()
            messages.success(request, 'Ruta creada exitosamente!')
            return redirect('rutas')
        else:
            messages.error(request, 'Error al crear la ruta. Revisa los campos.')
    else:
        form = RutaForm()
    
    return render(request, 'html/rutas/crear_ruta.html', {'form': form})

@staff_member_required
def eliminar_ruta(request, pk):
    ruta = get_object_or_404(Ruta, pk=pk)
    nombre = ruta.nombre_ruta
    ruta.delete()
    messages.success(request, f'Ruta "{nombre}" eliminada correctamente.')
    return redirect('rutas')

# ========== FAVORITOS ==========

@login_required
def marcar_favorita(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    UserRutaFavorita.objects.get_or_create(usuario=request.user, ruta=ruta)
    return redirect('detalle_ruta', ruta_id=ruta.id)

@login_required
def quitar_favorita(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    UserRutaFavorita.objects.filter(usuario=request.user, ruta=ruta).delete()
    return redirect('detalle_ruta', ruta_id=ruta.id)

#==================
# COMUNIDAD
#==================

def comunidad_view(request):
    publicaciones = Publicacion.objects.all().order_by('-fecha_publicacion')

    publicacion_form = PublicacionForm()
    comentario_form = ComentarioForm()

    if request.method == 'POST':
        # Comentario
        if 'comentario_submit' in request.POST:
            texto = request.POST.get("texto")
            publicacion_id = request.POST.get("publicacion_id")
            if texto and publicacion_id:
                try:
                    comentario = Comentario.objects.create(
                        usuario=request.user,
                        publicacion_id=int(publicacion_id),
                        texto=texto
                    )
                    messages.success(request, "Comentario agregado con éxito.")
                    return redirect("comunidad")
                except Exception as e:
                    print("⚠️ Error al guardar comentario:", e)
                    messages.error(request, "No se pudo guardar el comentario.")
            else:
                messages.error(request, "El comentario no puede estar vacío.")
        
        # Publicación
        else:
            publicacion_form = PublicacionForm(request.POST, request.FILES)
            if publicacion_form.is_valid():
                publicacion = publicacion_form.save(commit=False)
                publicacion.usuario = request.user
                publicacion.save()
                messages.success(request, "Publicación creada con éxito.")
                return redirect('comunidad')
            else:
                messages.error(request, "Error al crear publicación.")
                print("Errores de publicación:", publicacion_form.errors)

    context = {
        'publicaciones': publicaciones,
        'publicacion_form': publicacion_form,
        'comentario_form': ComentarioForm(),
    }
    return render(request, 'html/comunidad.html', context)

#=========================
# Buscador
#=========================
def buscar_rutas(request):
    query = request.GET.get('q', '').strip()

    if query:
        rutas = Ruta.objects.filter(nombre_ruta__icontains=query)

        if rutas.count() == 1:
            return redirect('detalle_ruta', ruta_id=rutas.first().id)
        elif rutas.exists():
            return render(request, 'html/lista_resultados.html', {'rutas': rutas, 'query': query})
        else:
            return render(request, 'html/sin_resultados.html', {'query': query})

    return redirect('rutas')

#==============================================
#Vista para recibir los datos del juego
#==============================================


# Vista para la pantalla de inicio
def trivia_inicio(request):
    """Pantalla de bienvenida donde el usuario ingresa su nombre"""
    context = {}
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
    return render(request, 'html/juegos/trivia/index.html', context)

# Vista para el menú de categorías
def trivia_menu(request):
    """Menú de selección de categorías"""
    context = {}
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
        # Obtener estadísticas del usuario
        try:
            estadisticas = EstadisticasUsuarioTrivia.objects.get(usuario=request.user)
            context['total_puntos'] = estadisticas.total_puntos
        except EstadisticasUsuarioTrivia.DoesNotExist:
            context['total_puntos'] = 0
    else:
        context['usuario_nombre'] = 'Invitado'
        context['total_puntos'] = 0
    
    return render(request, 'html/juegos/trivia/menu.html', context)

# Vista para el juego
def trivia_juego(request):
    """Pantalla del juego donde se muestran las preguntas"""
    categoria = request.GET.get('categoria', 'rutas')
    
    context = {
        'categoria': categoria,
    }
    
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
    
    return render(request, 'html/juegos/trivia/juego.html', context)

# Vista para la pantalla final
def trivia_final(request):
    """Pantalla final con los resultados"""
    return render(request, 'html/juegos/trivia/final.html')

# API para guardar resultados del juego
@require_http_methods(["POST"])
def guardar_resultado(request):
    """
    Endpoint para guardar los resultados del juego en la base de datos
    """
    try:
        # Obtener datos del POST
        data = json.loads(request.body)
        
        categoria = data.get('categoria')
        puntos = int(data.get('puntos', 0))
        respuestas_correctas = int(data.get('respuestas_correctas', 0))
        respuestas_incorrectas = int(data.get('respuestas_incorrectas', 0))
        duracion_segundos = data.get('duracion_segundos')
        
        # Validar datos
        if not categoria or categoria not in dict(HistorialJuegoTrivia.CATEGORIAS_CHOICES):
            return JsonResponse({
                'success': False,
                'error': 'Categoría inválida'
            }, status=400)
        
        # Solo guardar si el usuario está autenticado
        if request.user.is_authenticated:
            # Crear registro en el historial
            juego = HistorialJuegoTrivia.objects.create(
                usuario=request.user,
                categoria=categoria,
                puntos=puntos,
                respuestas_correctas=respuestas_correctas,
                respuestas_incorrectas=respuestas_incorrectas,
                duracion_segundos=duracion_segundos,
                fecha_juego=timezone.now()
            )
            
            # Las estadísticas se actualizan automáticamente por la señal
            
            return JsonResponse({
                'success': True,
                'message': 'Resultados guardados exitosamente',
                'juego_id': juego.id,
                'calificacion': juego.calificacion,
                'porcentaje': juego.porcentaje_acierto
            })
        else:
            # Usuario no autenticado - solo retornar éxito sin guardar
            return JsonResponse({
                'success': True,
                'message': 'Juego completado (no guardado - usuario invitado)',
                'guest': True
            })
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

# API para obtener estadísticas del usuario
@login_required
def obtener_estadisticas(request):
    """
    Endpoint para obtener las estadísticas del usuario actual
    """
    try:
        estadisticas = EstadisticasUsuarioTrivia.objects.get(usuario=request.user)
        
        # Obtener últimos 10 juegos
        ultimos_juegos = HistorialJuegoTrivia.objects.filter(
            usuario=request.user
        ).order_by('-fecha_juego')[:10]
        
        juegos_data = [{
            'categoria': juego.get_categoria_display(),
            'puntos': juego.puntos,
            'fecha': juego.fecha_juego.strftime('%d/%m/%Y %H:%M'),
            'calificacion': juego.calificacion
        } for juego in ultimos_juegos]
        
        return JsonResponse({
            'success': True,
            'estadisticas': {
                'total_juegos': estadisticas.total_juegos,
                'total_puntos': estadisticas.total_puntos,
                'mejor_puntaje': estadisticas.mejor_puntaje,
                'promedio_puntos': estadisticas.promedio_puntos,
                'tasa_acierto': estadisticas.tasa_acierto_global,
                'categoria_favorita': estadisticas.get_categoria_favorita_display() if estadisticas.categoria_favorita else 'N/A'
            },
            'ultimos_juegos': juegos_data
        })
        
    except EstadisticasUsuarioTrivia.DoesNotExist:
        return JsonResponse({
            'success': True,
            'estadisticas': {
                'total_juegos': 0,
                'total_puntos': 0,
                'mejor_puntaje': 0,
                'promedio_puntos': 0,
                'tasa_acierto': 0,
                'categoria_favorita': 'N/A'
            },
            'ultimos_juegos': []
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

# Vista opcional para ver el historial completo
@login_required
def historial_completo(request):
    """Vista para mostrar el historial completo de juegos del usuario"""
    juegos = HistorialJuegoTrivia.objects.filter(
        usuario=request.user
    ).order_by('-fecha_juego')
    
    try:
        estadisticas = EstadisticasUsuarioTrivia.objects.get(usuario=request.user)
    except EstadisticasUsuarioTrivia.DoesNotExist:
        estadisticas = None
    
    context = {
        'juegos': juegos,
        'estadisticas': estadisticas
    }
    
    return render(request, 'html/juegos/trivia/historial.html', context)

from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, F
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from datetime import timedelta
from .models import UserProfile, Walk, RankingSemanal

# ---------------------------------
# VISTA PRINCIPAL DE RANKING
# ---------------------------------
def mostrarRanking(request):
    """Vista del ranking - accesible para todos los usuarios"""
    
    # Obtener top 5 del ranking
    top_5 = obtener_top_5_semanal()
    
    # Inicializar variables por defecto
    user_profile = None
    user_walks = []
    chart_data = {'Semana Actual': [0, 0, 0]}
    
    # SOLO si el usuario está autenticado, obtener sus datos
    if request.user.is_authenticated:
        try:
            # Crear UserProfile si no existe
            user_profile, created = UserProfile.objects.get_or_create(
                usuario=request.user,
                defaults={
                    'total_puntos': 0,
                    'puntos_mensuales': 0,
                    'puntos_semanales': 0,
                    'distancia_total_km': 0,
                    'dias_activos': 0
                }
            )
            
            # Caminatas recientes (solo 3)
            user_walks = Walk.objects.filter(
                usuario=request.user
            ).order_by('-fecha')[:3]
            
            # Datos para el gráfico
            chart_data = {
                'Semana Actual': [
                    user_profile.puntos_semanales,
                    round(user_profile.distancia_total_km, 2),
                    user_profile.dias_activos
                ]
            }
        except Exception as e:
            # Si hay cualquier error, usar valores por defecto
            print(f"Error al obtener datos del usuario: {e}")
            user_profile = None
            user_walks = []
            chart_data = {'Semana Actual': [0, 0, 0]}
    
    context = {
        'monthly_ranking': top_5,
        'chart_data': json.dumps(chart_data),
        'user_walks': user_walks,
        'user_profile': user_profile,
        'user_authenticated': request.user.is_authenticated,
    }
    
    return render(request, 'html/ranking.html', context)
# ---------------------------------
# API: TOP 5 RANKING SEMANAL
# ---------------------------------
def obtener_top_5_semanal():
    """Obtiene los top 5 usuarios de la semana - NO requiere usuario autenticado"""
    try:
        top_5 = UserProfile.objects.all().order_by('-puntos_semanales')[:5]
        return top_5
    except Exception as e:
        print(f"Error al obtener top 5: {e}")
        return []

def api_recorridos_top5(request):
    """Obtiene los recorridos de los top 5 usuarios - NO requiere autenticación"""
    try:
        top_5_profiles = obtener_top_5_semanal()
        top_5_user_ids = [p.usuario.id for p in top_5_profiles]
        
        now = timezone.now()
        start_of_week = now - timedelta(days=now.weekday())
        
        recorridos = Walk.objects.filter(
            usuario_id__in=top_5_user_ids,
            fecha__gte=start_of_week.date(),
            coordenadas_recorrido__isnull=False
        ).values('usuario__username', 'coordenadas_recorrido', 'titulo', 'puntos_caminata')
        
        data = []
        for r in recorridos:
            coords = r['coordenadas_recorrido'] or []
            if coords and len(coords) > 0:
                coords_formatted = [[c[0], c[1]] for c in coords if len(c) >= 2]
                if coords_formatted:
                    data.append({
                        'user': r['usuario__username'],
                        'coords': coords_formatted,
                        'titulo': r['titulo'],
                        'puntos': r['puntos_caminata']
                    })
        
        return JsonResponse(data, safe=False)
    except Exception as e:
        print(f"Error en api_recorridos_top5: {e}")
        return JsonResponse([], safe=False)

# ---------------------------------
# API: ESTADÍSTICAS DEL USUARIO EN TIEMPO REAL
# ---------------------------------
@login_required
def api_estadisticas_usuario(request):
    """API para obtener estadísticas del usuario actual"""
    user_profile, created = UserProfile.objects.get_or_create(
        usuario=request.user,
        defaults={
            'total_puntos': 0,
            'puntos_mensuales': 0,
            'puntos_semanales': 0,
            'distancia_total_km': 0,
            'dias_activos': 0
        }
    )
    
    data = {
        'puntos_semanales': user_profile.puntos_semanales,
        'distancia_total_km': round(user_profile.distancia_total_km, 2),
        'dias_activos': user_profile.dias_activos,
        'total_puntos': user_profile.total_puntos,
    }
    
    return JsonResponse(data)

# ---------------------------------
# API: ACTUALIZAR POSICIÓN EN TIEMPO REAL
# ---------------------------------
@csrf_exempt
@login_required
def api_actualizar_posicion(request):
    """
    API que recibe las coordenadas del usuario mientras camina
    y actualiza sus puntos en tiempo real
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            lat = data.get('lat')
            lng = data.get('lng')
            distancia_metros = data.get('distancia_metros', 0)  # Distancia recorrida desde último punto
            walk_id = data.get('walk_id')  # ID de la caminata actual
            
            # Obtener el perfil del usuario
            user_profile = UserProfile.objects.get(usuario=request.user)
            
            # Calcular puntos: 5 metros = 10 puntos
            puntos_ganados = int((distancia_metros / 5) * 10)
            distancia_km = distancia_metros / 1000
            
            # Actualizar estadísticas
            user_profile.actualizar_estadisticas(puntos_ganados, distancia_km)
            
            # Actualizar la caminata en progreso
            if walk_id:
                walk = Walk.objects.get(id=walk_id, usuario=request.user)
                
                # Agregar coordenada al recorrido
                if not walk.coordenadas_recorrido:
                    walk.coordenadas_recorrido = []
                
                walk.coordenadas_recorrido.append([lat, lng, timezone.now().isoformat()])
                walk.distancia_km += distancia_km
                walk.puntos_caminata += puntos_ganados
                walk.save()
            
            return JsonResponse({
                'success': True,
                'puntos_totales': user_profile.puntos_semanales,
                'distancia_total_km': round(user_profile.distancia_total_km, 2),
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)


# ---------------------------------
# API: RECORRIDOS DE TOP 5 (MAPA)
# ---------------------------------
@login_required
def api_top_5_ranking(request):
    """API para obtener top 5 en tiempo real (polling cada 10s)"""
    top_5 = obtener_top_5_semanal()
    
    data = []
    for idx, profile in enumerate(top_5, 1):
        data.append({
            'posicion': idx,
            'username': profile.usuario.username,
            'nombre_completo': f"{profile.usuario.first_name} {profile.usuario.last_name}",
            'puntos': profile.puntos_semanales,
            'distancia_km': round(profile.distancia_total_km, 2),
        })
    
    return JsonResponse(data, safe=False)

# ---------------------------------
# API: RANKING COMPLETO
# ---------------------------------
@login_required
def api_ranking_completo(request):
    """Obtiene el ranking completo de todos los usuarios"""
    ranking_completo = UserProfile.objects.all().order_by('-puntos_semanales')
    
    data = []
    for idx, profile in enumerate(ranking_completo, 1):
        # Obtener total de caminatas de la semana
        now = timezone.now()
        start_of_week = now - timedelta(days=now.weekday())
        
        total_caminatas = Walk.objects.filter(
            usuario=profile.usuario,
            fecha__gte=start_of_week.date()
        ).count()
        
        data.append({
            'posicion': idx,
            'username': profile.usuario.username,
            'nombre_completo': f"{profile.usuario.first_name} {profile.usuario.last_name}",
            'puntos_semanales': profile.puntos_semanales,
            'distancia_km': round(profile.distancia_total_km, 2),
            'dias_activos': profile.dias_activos,
            'total_caminatas': total_caminatas,
        })
    
    return JsonResponse(data, safe=False)