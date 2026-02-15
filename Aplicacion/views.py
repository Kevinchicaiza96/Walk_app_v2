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
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q, F, Sum
from django.utils.timezone import now
from django.contrib.auth import get_user_model
from datetime import timedelta
#---------------------------------------------------
# IMPORTAR MODELOS NUEVOS
from .models import Experiencia, Comentario  # Antes: Publicacion
from .models import Ruta, Recorrido, RutaRecorrida, RutaFavorita
from .models import Usuario, Estadistica, Ranking, Semana
from .models import Galeria
#----------------------------------------------------
from .forms import PublicacionForm, ComentarioForm
from .forms import RegistroUsuarioForms, LoginForm, RutaForm
from .utils import account_activation_token
#--------------------------------------------
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils import timezone
from django.conf import settings
#---------------------------------------------------
import json
from geopy.distance import geodesic
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.http import HttpResponse
from django.urls import reverse

# ========== HOME Y SECCIONES GENERALES ==========
def mostrarHome(request):
    rutas = Ruta.objects.filter(activa=True)
    dificultad = request.GET.get('dificultad')
    buscar = request.GET.get('buscar')
    distancia_param = request.GET.get('distancia')

    if dificultad:
        rutas = rutas.filter(dificultad__iexact=dificultad)
    if buscar:
        rutas = rutas.filter(nombre__icontains=buscar)
    if distancia_param:
        try:
            distancia = float(distancia_param)
            rutas = rutas.filter(distancia_km__lte=distancia)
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

                # Verificar si el correo ya existe
                if Usuario.objects.filter(email=email).exists():
                    messages.error(request, 'El correo ya está registrado. Usa otro diferente.')
                    return render(request, 'mi_app_registro/registro.html', {'form': form})

                # Validar contraseña
                validate_password(password)

                # Crear usuario inactivo
                user = Usuario.objects.create_user(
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
            print(form.errors)
            messages.error(request, 'Revisa los campos del formulario.')
    
    else:
        form = RegistroUsuarioForms()

    return render(request, 'mi_app_registro/registro.html', {'form': form})

# ========== ACTIVAR CUENTA ==========
def activar_cuenta(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Usuario.objects.get(pk=uid)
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

    # Top 5 rutas más vistas (usa veces_completada ahora)
    rutas_top = Ruta.objects.filter(activa=True).order_by('-veces_completada')[:5]
    rutas_nombres = [ruta.nombre for ruta in rutas_top]
    rutas_vistas = [ruta.veces_completada for ruta in rutas_top]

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
    usuarios = Usuario.objects.all().order_by('-fecha_registro')
    return render(request, 'admin/admin_usuarios.html', {'usuarios': usuarios})

# ========== PERFIL USUARIO ==========
@login_required
def perfil_usuario(request):
    usuario = request.user

    # Rutas recorridas (usando nuevo modelo RutaRecorrida)
    rutas_recorridas = RutaRecorrida.objects.filter(usuario=usuario)

    # Total kilómetros y horas
    total_km = sum([r.ruta.distancia_km for r in rutas_recorridas if r.ruta.distancia_km])
    total_horas = len(rutas_recorridas) * 3  # Supongamos 3h por ruta

    # Rutas favoritas
    rutas_favoritas = RutaFavorita.objects.filter(usuario=usuario).select_related('ruta')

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
    
    # Crear recorrido usando el nuevo modelo
    recorrido, created = Recorrido.objects.get_or_create(
        usuario=request.user,
        ruta=ruta,
        estado='EN_PROGRESO',
        defaults={
            'titulo': f"Recorrido de {ruta.nombre}",
            'ubicacion': ruta.ubicacion,
            'fecha_inicio': timezone.now(),
            'distancia_km': 0,
            'duracion_segundos': 0,
            'puntos_obtenidos': 0,
            'coordenadas_recorrido': []
        }
    )
    
    return render(request, 'html/rutas/iniciar_ruta.html', {
        'ruta': ruta,
        'recorrido_id': recorrido.id  # Cambio: walk_id -> recorrido_id
    })

@csrf_exempt
@login_required
def guardar_posicion(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        ruta_id = data.get('ruta_id')
        recorrido_id = data.get('recorrido_id')  # Nuevo parámetro
        lat = data.get('lat')
        lng = data.get('lng')
        timestamp = timezone.now()
        
        if recorrido_id:
            # Usar recorrido_id directamente
            recorrido = get_object_or_404(Recorrido, id=recorrido_id, usuario=request.user)
        elif ruta_id:
            # Buscar por ruta_id
            ruta = get_object_or_404(Ruta, id=ruta_id)
            recorrido, created = Recorrido.objects.get_or_create(
                usuario=request.user,
                ruta=ruta,
                estado='EN_PROGRESO',
                defaults={
                    'titulo': f"Recorrido de {ruta.nombre}",
                    'ubicacion': ruta.ubicacion,
                    'fecha_inicio': timezone.now(),
                    'coordenadas_recorrido': []
                }
            )
        else:
            return JsonResponse({'status': 'error', 'message': 'ID no proporcionado'})
        
        # Agregar coordenada al recorrido
        coords = recorrido.coordenadas_recorrido or []
        coords.append([lat, lng, timestamp.isoformat()])
        recorrido.coordenadas_recorrido = coords
        recorrido.save()
        
        return JsonResponse({'status': 'ok'})
    
    return JsonResponse({'status': 'error'})

@login_required
def terminar_ruta(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    
    # Buscar recorrido en progreso
    recorrido = Recorrido.objects.filter(
        usuario=request.user,
        ruta=ruta,
        estado='EN_PROGRESO'
    ).first()
    
    if not recorrido:
        messages.error(request, 'No se encontró un recorrido en progreso.')
        return redirect('rutas')
    
    # Calcular distancia y tiempo
    coords = recorrido.coordenadas_recorrido or []
    
    if len(coords) > 1:
        total_distance = 0
        start_time = timezone.datetime.fromisoformat(coords[0][2])
        end_time = timezone.datetime.fromisoformat(coords[-1][2])
        duracion_segundos = (end_time - start_time).total_seconds()
        
        for i in range(1, len(coords)):
            prev = (coords[i-1][0], coords[i-1][1])
            curr = (coords[i][0], coords[i][1])
            total_distance += geodesic(prev, curr).km
        
        recorrido.distancia_km = total_distance
        recorrido.duracion_segundos = int(duracion_segundos)
        recorrido.save()
        
        # Finalizar recorrido (esto calcula y otorga puntos automáticamente)
        recorrido.finalizar_recorrido()
        
        messages.success(request, f'¡Recorrido completado! Ganaste {recorrido.puntos_obtenidos} puntos.')
    
    return redirect('rutas')

# ==================== Generar QR de ruta ====================
def generar_qr_ruta(request, ruta_id):
    """Genera un código QR para compartir la ruta"""
    ruta = get_object_or_404(Ruta, id=ruta_id)
    
    url = request.build_absolute_uri(reverse('detalle_ruta', args=[ruta_id]))
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='image/png')
    response['Content-Disposition'] = f'inline; filename="qr_ruta_{ruta.nombre}.png"'
    return response

# ========== CRUD RUTAS ==========
def lista_rutas(request):
    """Vista para mostrar todas las rutas disponibles"""
    rutas = Ruta.objects.filter(activa=True).order_by('nombre')
    
    dificultad = request.GET.get('dificultad')
    buscar = request.GET.get('buscar')
    
    if dificultad:
        rutas = rutas.filter(dificultad__iexact=dificultad)
    if buscar:
        rutas = rutas.filter(nombre__icontains=buscar)
    
    return render(request, 'html/rutas.html', {'rutas': rutas})

def detalle_ruta(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    
    # Incrementar el contador
    ruta.veces_completada = F('veces_completada') + 1
    ruta.save(update_fields=['veces_completada'])
    ruta.refresh_from_db()
    
    es_favorita = False
    if request.user.is_authenticated:
        es_favorita = RutaFavorita.objects.filter(usuario=request.user, ruta=ruta).exists()
    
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
    nombre = ruta.nombre
    ruta.delete()
    messages.success(request, f'Ruta "{nombre}" eliminada correctamente.')
    return redirect('rutas')

# ========== FAVORITOS ==========
@login_required
def marcar_favorita(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    RutaFavorita.objects.get_or_create(usuario=request.user, ruta=ruta)
    messages.success(request, f'{ruta.nombre} agregada a favoritos.')
    return redirect('detalle_ruta', ruta_id=ruta.id)

@login_required
def quitar_favorita(request, ruta_id):
    ruta = get_object_or_404(Ruta, id=ruta_id)
    RutaFavorita.objects.filter(usuario=request.user, ruta=ruta).delete()
    messages.info(request, f'{ruta.nombre} eliminada de favoritos.')
    return redirect('detalle_ruta', ruta_id=ruta.id)

#================== COMUNIDAD ==================
def comunidad_view(request):
    # CAMBIO: Publicacion -> Experiencia
    experiencias = Experiencia.objects.filter(publicado=True).order_by('-fecha_publicacion')

    publicacion_form = PublicacionForm()
    comentario_form = ComentarioForm()

    if request.method == 'POST':
        # Comentario
        if 'comentario_submit' in request.POST:
            texto = request.POST.get("texto")
            experiencia_id = request.POST.get("publicacion_id")  # Mantener nombre del campo HTML
            if texto and experiencia_id:
                try:
                    comentario = Comentario.objects.create(
                        usuario=request.user,
                        experiencia_id=int(experiencia_id),  # CAMBIO: publicacion_id -> experiencia_id
                        contenido=texto  # CAMBIO: texto -> contenido
                    )
                    messages.success(request, "Comentario agregado con éxito.")
                    return redirect("comunidad")
                except Exception as e:
                    print("⚠️ Error al guardar comentario:", e)
                    messages.error(request, "No se pudo guardar el comentario.")
            else:
                messages.error(request, "El comentario no puede estar vacío.")
        
        # Publicación/Experiencia
        else:
            publicacion_form = PublicacionForm(request.POST, request.FILES)
            if publicacion_form.is_valid():
                experiencia = publicacion_form.save(commit=False)
                experiencia.usuario = request.user
                experiencia.save()
                messages.success(request, "Experiencia creada con éxito.")
                return redirect('comunidad')
            else:
                messages.error(request, "Error al crear experiencia.")
                print("Errores:", publicacion_form.errors)

    context = {
        'publicaciones': experiencias,  # Para compatibilidad con template
        'publicacion_form': publicacion_form,
        'comentario_form': ComentarioForm(),
    }
    return render(request, 'html/comunidad.html', context)

#========================= Buscador =========================
def buscar_rutas(request):
    query = request.GET.get('q', '').strip()

    if query:
        rutas = Ruta.objects.filter(nombre__icontains=query, activa=True)

        if rutas.count() == 1:
            return redirect('detalle_ruta', ruta_id=rutas.first().id)
        elif rutas.exists():
            return render(request, 'html/lista_resultados.html', {'rutas': rutas, 'query': query})
        else:
            return render(request, 'html/sin_resultados.html', {'query': query})

    return redirect('rutas')

#============================================== 
# VISTAS DE TRIVIA (SIN CAMBIOS - NO USA MODELOS)
#==============================================
def trivia_inicio(request):
    context = {}
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
    return render(request, 'html/juegos/trivia/index.html', context)

def trivia_menu(request):
    context = {}
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
        # TODO: Implementar estadísticas de trivia en el futuro
        context['total_puntos'] = 0
    else:
        context['usuario_nombre'] = 'Invitado'
        context['total_puntos'] = 0
    
    return render(request, 'html/juegos/trivia/menu.html', context)

def trivia_juego(request):
    categoria = request.GET.get('categoria', 'rutas')
    
    context = {
        'categoria': categoria,
    }
    
    if request.user.is_authenticated:
        context['usuario_nombre'] = request.user.username
    
    return render(request, 'html/juegos/trivia/juego.html', context)

def trivia_final(request):
    return render(request, 'html/juegos/trivia/final.html')

# API para guardar resultados (TODO: Implementar con nuevos modelos)
@require_http_methods(["POST"])
def guardar_resultado(request):
    try:
        data = json.loads(request.body)
        
        if request.user.is_authenticated:
            # TODO: Guardar en modelo de trivia cuando esté implementado
            return JsonResponse({
                'success': True,
                'message': 'Resultados guardados (pendiente implementación)',
            })
        else:
            return JsonResponse({
                'success': True,
                'message': 'Juego completado (invitado)',
                'guest': True
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
def obtener_estadisticas(request):
    # TODO: Implementar con modelo de trivia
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

@login_required
def historial_completo(request):
    # TODO: Implementar con modelo de trivia
    context = {
        'juegos': [],
        'estadisticas': None
    }
    return render(request, 'html/juegos/trivia/historial.html', context)

#============================================== 
# RANKING
#==============================================
def obtener_top_5_semanal():
    """Obtiene los top 5 usuarios de la semana"""
    try:
        semana_actual = Semana.obtener_semana_actual()
        top_5 = Ranking.objects.filter(
            semana=semana_actual,
            tipo='SEMANAL'
        ).select_related('usuario').order_by('posicion')[:5]
        return top_5
    except Exception as e:
        print(f"Error al obtener top 5: {e}")
        return []

def mostrarRanking(request):
    """Vista del ranking"""
    top_5 = obtener_top_5_semanal()
    
    user_estadisticas = None
    user_recorridos = []
    chart_data = {'Semana Actual': [0, 0, 0]}
    
    if request.user.is_authenticated:
        try:
            user_estadisticas, created = Estadistica.objects.get_or_create(
                usuario=request.user
            )
            
            # Recorridos recientes
            user_recorridos = Recorrido.objects.filter(
                usuario=request.user,
                estado='COMPLETADO'
            ).order_by('-fecha_fin')[:3]
            
            # Datos para gráfico
            chart_data = {
                'Semana Actual': [
                    user_estadisticas.total_recorridos,
                    float(user_estadisticas.total_distancia_km),
                    user_estadisticas.dias_activos
                ]
            }
        except Exception as e:
            print(f"Error: {e}")
    
    context = {
        'monthly_ranking': top_5,
        'chart_data': json.dumps(chart_data),
        'user_walks': user_recorridos,
        'user_profile': user_estadisticas,
        'user_authenticated': request.user.is_authenticated,
    }
    
    return render(request, 'html/ranking.html', context)

def api_recorridos_top5(request):
    """Obtiene recorridos de top 5"""
    try:
        top_5 = obtener_top_5_semanal()
        top_5_user_ids = [r.usuario.id for r in top_5]
        
        semana_actual = Semana.obtener_semana_actual()
        
        recorridos = Recorrido.objects.filter(
            usuario_id__in=top_5_user_ids,
            fecha_inicio__gte=semana_actual.fecha_inicio,
            coordenadas_recorrido__isnull=False,
            estado='COMPLETADO'
        ).values('usuario__username', 'coordenadas_recorrido', 'titulo', 'puntos_obtenidos')
        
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
                        'puntos': r['puntos_obtenidos']
                    })
        
        return JsonResponse(data, safe=False)
    except Exception as e:
        print(f"Error: {e}")
        return JsonResponse([], safe=False)

@login_required
def api_estadisticas_usuario(request):
    """API para obtener estadísticas del usuario"""
    estadisticas, created = Estadistica.objects.get_or_create(
        usuario=request.user
    )
    
    data = {
        'puntos_semanales': request.user.puntos_totales,  # Temporal
        'distancia_total_km': float(estadisticas.total_distancia_km),
        'dias_activos': estadisticas.dias_activos,
        'total_puntos': request.user.puntos_totales,
    }
    
    return JsonResponse(data)

@csrf_exempt
@login_required
def api_actualizar_posicion(request):
    """API para actualizar posición en tiempo real"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            lat = data.get('lat')
            lng = data.get('lng')
            distancia_metros = data.get('distancia_metros', 0)
            recorrido_id = data.get('recorrido_id')  # Cambio: walk_id -> recorrido_id
            
            # Calcular puntos
            puntos_ganados = int((distancia_metros / 5) * 10)
            distancia_km = distancia_metros / 1000
            
            # Actualizar recorrido
            if recorrido_id:
                recorrido = Recorrido.objects.get(id=recorrido_id, usuario=request.user)
                
                if not recorrido.coordenadas_recorrido:
                    recorrido.coordenadas_recorrido = []
                
                recorrido.coordenadas_recorrido.append([lat, lng, timezone.now().isoformat()])
                recorrido.distancia_km += distancia_km
                recorrido.puntos_obtenidos += puntos_ganados
                recorrido.save()
                
                # Actualizar usuario
                request.user.puntos_totales += puntos_ganados
                request.user.save()
            
            return JsonResponse({
                'success': True,
                'puntos_totales': request.user.puntos_totales,
                'distancia_total_km': float(recorrido.distancia_km) if recorrido_id else 0,
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

@login_required
def api_top_5_ranking(request):
    """API para obtener top 5"""
    top_5 = obtener_top_5_semanal()
    
    data = []
    for idx, ranking in enumerate(top_5, 1):
        data.append({
            'posicion': ranking.posicion,
            'username': ranking.usuario.username,
            'nombre_completo': f"{ranking.usuario.first_name} {ranking.usuario.last_name}",
            'puntos': ranking.puntos,
            'distancia_km': float(ranking.distancia_km),
        })
    
    return JsonResponse(data, safe=False)

@login_required
def api_ranking_completo(request):
    """Ranking completo de usuarios"""
    semana_actual = Semana.obtener_semana_actual()
    
    rankings = Ranking.objects.filter(
        semana=semana_actual,
        tipo='SEMANAL'
    ).select_related('usuario').order_by('posicion')
    
    data = []
    for ranking in rankings:
        data.append({
            'posicion': ranking.posicion,
            'username': ranking.usuario.username,
            'nombre_completo': f"{ranking.usuario.first_name} {ranking.usuario.last_name}",
            'puntos_semanales': ranking.puntos,
            'distancia_km': float(ranking.distancia_km),
            'dias_activos': 0,  # TODO: Calcular
            'total_caminatas': ranking.recorridos_completados,
        })
    
    return JsonResponse(data, safe=False)