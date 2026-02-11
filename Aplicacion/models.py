from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

# MODELO PERSONALIZADO DE USUARIO
class UsuarioPersonalizado(AbstractUser):
    email = models.EmailField(unique=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    puntos_totales = models.IntegerField(default=0)
    
    def __str__(self):
        return self.username

# MODELO DE RUTA
class Ruta(models.Model):
    DIFICULTAD_CHOICES = [
        ('FACIL', 'Fácil'),
        ('MODERADO', 'Moderado'),
        ('DIFICIL', 'Difícil'),
        ('EXTREMO', 'Extremo'),
    ]
    
    nombre_ruta = models.CharField(max_length=255, verbose_name="Nombre de la Ruta")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    imagen = models.ImageField(upload_to='rutas_imagenes/', blank=True, null=True)
    longitud = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Longitud (km)")
    
    # COORDENADAS - YA EXISTE (perfecto para el mapa)
    coordenadas_ruta = models.JSONField(blank=True, null=True, verbose_name="Coordenadas de la Ruta")
    # Formato: [[lat1, lng1], [lat2, lng2], ...]
    
    # NUEVOS CAMPOS PARA MÓVIL
    lat_inicio = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="Latitud de Inicio")
    lng_inicio = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="Longitud de Inicio")
    lat_fin = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="Latitud de Fin")
    lng_fin = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="Longitud de Fin")
    elevacion_metros = models.IntegerField(null=True, blank=True, verbose_name="Elevación/Desnivel (metros)")
    tiempo_estimado_horas = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name="Tiempo Estimado (horas)")
    
    # CAMPOS EXISTENTES
    dificultad = models.CharField(
        max_length=50,
        choices=DIFICULTAD_CHOICES,
        default='MODERADO',
        verbose_name="Dificultad"
    )
    
    duracion_estimada = models.CharField(max_length=100, blank=True, null=True, verbose_name="Duración Estimada")
    ubicacion_inicio = models.CharField(max_length=255, blank=True, null=True, verbose_name="Ubicación de Inicio")
    ubicacion_fin = models.CharField(max_length=255, blank=True, null=True, verbose_name="Ubicación de Fin")
    ubicacion = models.CharField(max_length=255, blank=True, null=True, verbose_name="Ubicación General")
    puntos_interes = models.TextField(blank=True, null=True, verbose_name="Puntos de Interés")
    vistas = models.PositiveIntegerField(default=0)
    
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='rutas_creadas',
        verbose_name="Creada por"
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    usuarios_favoritos = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='UserRutaFavorita',
        related_name='rutas_favoritas',
        verbose_name="Marcada como Favorita por"
    )

    class Meta:
        verbose_name = "Ruta"
        verbose_name_plural = "Rutas"
        ordering = ['nombre_ruta']

    def __str__(self):
        return self.nombre_ruta
    
    # MÉTODO HELPER PARA API
    def to_dict(self):
        """Convierte la ruta a diccionario para la API"""
        return {
            'id': self.id,
            'nombre_ruta': self.nombre_ruta,
            'descripcion': self.descripcion or '',
            'imagen': self.imagen.url if self.imagen else None,
            'longitud_km': float(self.longitud),
            'dificultad': self.dificultad,
            'dificultad_display': self.get_dificultad_display(),
            'duracion_estimada': self.duracion_estimada or '',
            'tiempo_estimado_horas': float(self.tiempo_estimado_horas) if self.tiempo_estimado_horas else None,
            'ubicacion': self.ubicacion or '',
            'ubicacion_inicio': self.ubicacion_inicio or '',
            'ubicacion_fin': self.ubicacion_fin or '',
            'elevacion_metros': self.elevacion_metros,
            'puntos_interes': self.puntos_interes or '',
            'vistas': self.vistas,
            'coordenadas': self.coordenadas_ruta or [],
            'punto_inicio': {
                'lat': float(self.lat_inicio) if self.lat_inicio else None,
                'lng': float(self.lng_inicio) if self.lng_inicio else None
            } if self.lat_inicio and self.lng_inicio else None,
            'punto_fin': {
                'lat': float(self.lat_fin) if self.lat_fin else None,
                'lng': float(self.lng_fin) if self.lng_fin else None
            } if self.lat_fin and self.lng_fin else None,
        }

# MODELO: RUTA FAVORITA
class UserRutaFavorita(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favoritas_intermedias'
    )
    ruta = models.ForeignKey(
        Ruta,
        on_delete=models.CASCADE,
        related_name='favorita_por_usuarios'
    )
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'ruta')
        verbose_name = "Ruta Favorita de Usuario"
        verbose_name_plural = "Rutas Favoritas de Usuarios"

    def __str__(self):
        return f"{self.usuario.username} - {self.ruta.nombre_ruta}"

# MODELO: RUTA RECORRIDA
class RutaRecorrida(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    ruta = models.ForeignKey(Ruta, on_delete=models.CASCADE)
    fecha = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.ruta.nombre_ruta}"

# COMUNIDAD
class Publicacion(models.Model):
    usuario = models.ForeignKey(UsuarioPersonalizado, on_delete=models.CASCADE)
    ruta = models.ForeignKey(Ruta, on_delete=models.CASCADE, null=True, blank=True)
    texto = models.TextField(max_length=500)
    imagen = models.ImageField(upload_to='publicaciones/', blank=True, null=True)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.fecha_publicacion}"


class Comentario(models.Model):
    publicacion = models.ForeignKey(Publicacion, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(UsuarioPersonalizado, on_delete=models.CASCADE)
    texto = models.TextField(max_length=300)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} comentó en {self.publicacion}"

# MODELO DE JUEGOS 
class HistorialJuegoTrivia(models.Model):
    CATEGORIAS_CHOICES = [
        ('rutas', 'Rutas'),
        ('equipo', 'Equipo'),
        ('seguridad', 'Seguridad'),
        ('flora-fauna', 'Flora y Fauna'),
        ('tecnicas', 'Técnicas'),
        ('lugares', 'Lugares Icónicos'),
    ]
    
    usuario = models.ForeignKey(
        UsuarioPersonalizado,
        on_delete=models.CASCADE,
        related_name='juegos_trivia',
        verbose_name='Usuario'
    )
    
    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIAS_CHOICES,
        verbose_name='Categoría/Nivel'
    )
    
    puntos = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(500)],
        verbose_name='Puntos Obtenidos'
    )
    
    respuestas_correctas = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name='Respuestas Correctas'
    )
    
    respuestas_incorrectas = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name='Respuestas Incorrectas'
    )
    
    fecha_juego = models.DateTimeField(
        default=timezone.now,
        verbose_name='Fecha y Hora del Juego'
    )
    
    duracion_segundos = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Duración (segundos)'
    )
    
    class Meta:
        verbose_name = 'Historial de Juego'
        verbose_name_plural = 'Historial de Juegos'
        ordering = ['-fecha_juego']
        indexes = [
            models.Index(fields=['-fecha_juego']),
            models.Index(fields=['usuario', '-fecha_juego']),
            models.Index(fields=['categoria']),
        ]
    
    def __str__(self):
        return f"{self.usuario.username} - {self.get_categoria_display()} - {self.puntos} pts"
    
    @property
    def porcentaje_acierto(self):
        total = self.respuestas_correctas + self.respuestas_incorrectas
        if total == 0:
            return 0
        return round((self.respuestas_correctas / total) * 100, 2)
    
    @property
    def calificacion(self):
        porcentaje = self.porcentaje_acierto
        if porcentaje >= 90:
            return "Excelente"
        elif porcentaje >= 70:
            return "Muy Bien"
        elif porcentaje >= 50:
            return "Bien"
        else:
            return "Necesita Mejorar"
    
    def save(self, *args, **kwargs):
        total_respuestas = self.respuestas_correctas + self.respuestas_incorrectas
        if total_respuestas > 5:
            raise ValueError("El total de respuestas no puede exceder 5")
        
        puntos_esperados = self.respuestas_correctas * 100
        if self.puntos != puntos_esperados:
            self.puntos = puntos_esperados
        
        super().save(*args, **kwargs)


class EstadisticasUsuarioTrivia(models.Model):
    usuario = models.OneToOneField(
        UsuarioPersonalizado,
        on_delete=models.CASCADE,
        related_name='estadisticas_trivia',
        verbose_name='Usuario'
    )
    
    total_juegos = models.IntegerField(default=0, verbose_name='Total de Juegos')
    total_puntos = models.IntegerField(default=0, verbose_name='Puntos Totales Acumulados')
    mejor_puntaje = models.IntegerField(default=0, verbose_name='Mejor Puntaje')
    categoria_favorita = models.CharField(max_length=20, blank=True, null=True, verbose_name='Categoría Favorita')
    total_correctas = models.IntegerField(default=0, verbose_name='Total Respuestas Correctas')
    total_incorrectas = models.IntegerField(default=0, verbose_name='Total Respuestas Incorrectas')
    ultima_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')
    
    class Meta:
        verbose_name = 'Estadística de Usuario'
        verbose_name_plural = 'Estadísticas de Usuarios'
    
    def __str__(self):
        return f"Estadísticas de {self.usuario.username}"
    
    @property
    def promedio_puntos(self):
        if self.total_juegos == 0:
            return 0
        return round(self.total_puntos / self.total_juegos, 2)
    
    @property
    def tasa_acierto_global(self):
        total = self.total_correctas + self.total_incorrectas
        if total == 0:
            return 0
        return round((self.total_correctas / total) * 100, 2)
    
    def actualizar_estadisticas(self, juego):
        self.total_juegos += 1
        self.total_puntos += juego.puntos
        self.total_correctas += juego.respuestas_correctas
        self.total_incorrectas += juego.respuestas_incorrectas
        
        if juego.puntos > self.mejor_puntaje:
            self.mejor_puntaje = juego.puntos
        
        from django.db.models import Count
        categoria_mas_jugada = HistorialJuegoTrivia.objects.filter(
            usuario=self.usuario
        ).values('categoria').annotate(
            count=Count('categoria')
        ).order_by('-count').first()
        
        if categoria_mas_jugada:
            self.categoria_favorita = categoria_mas_jugada['categoria']
        
        self.save()

# Señales
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=HistorialJuegoTrivia)
def actualizar_estadisticas_usuario(sender, instance, created, **kwargs):
    if created and instance.usuario:
        estadisticas, created = EstadisticasUsuarioTrivia.objects.get_or_create(
            usuario=instance.usuario
        )
        estadisticas.actualizar_estadisticas(instance)

# MODELO DE MAPA ROTO
class MapaRoto(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    mapas_resueltos = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.usuario.username} - {self.mapas_resueltos} mapas"

# MODELO DE RANKING
class UserProfile(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil'
    )
    total_puntos = models.IntegerField(default=0)
    puntos_mensuales = models.IntegerField(default=0)
    puntos_semanales = models.IntegerField(default=0)
    distancia_total_km = models.FloatField(default=0)
    dias_activos = models.IntegerField(default=0)
    ultima_actividad = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return self.usuario.username
    
    def actualizar_estadisticas(self, puntos, distancia_km):
        self.puntos_semanales += puntos
        self.total_puntos += puntos
        self.puntos_mensuales += puntos
        self.distancia_total_km += distancia_km
        
        hoy = timezone.now().date()
        if self.ultima_actividad != hoy:
            self.dias_activos += 1
            self.ultima_actividad = hoy
        
        self.save()


class Walk(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=100)
    localizacion = models.CharField(max_length=100)
    fecha = models.DateField()
    distancia_km = models.FloatField()
    duracion_segundos = models.IntegerField(default=0, verbose_name="Duración en Segundos")
    duration_horas = models.FloatField(default=0, verbose_name="Duración en Horas")
    puntos_caminata = models.IntegerField()
    image = models.ImageField(upload_to='walks/', blank=True, null=True)
    en_progreso = models.BooleanField(default=False)
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    coordenadas_recorrido = models.JSONField(blank=True, null=True, verbose_name="Coordenadas del Recorrido")
    
    def __str__(self):
        return self.titulo
    
    def calcular_puntos_por_distancia(self, distancia_metros):
        return int((distancia_metros / 5) * 10)


class RankingSemanal(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    semana_inicio = models.DateField()
    semana_fin = models.DateField()
    puntos_semana = models.IntegerField()
    distancia_semana = models.FloatField()
    posicion = models.IntegerField()
    
    class Meta:
        ordering = ['posicion']
        unique_together = ['usuario', 'semana_inicio']
    
    def __str__(self):
        return f"{self.usuario.username} - Semana {self.semana_inicio}"