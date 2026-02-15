from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import datetime, timedelta


# ============================================================================
# CRUD 1: USUARIOS Y ROLES
# ============================================================================

class Rol(models.Model):
    """
    Roles del sistema (Admin, Usuario, Moderador, etc.)
    """
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre del Rol")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Rol"
        verbose_name_plural = "Roles"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


class Usuario(AbstractUser):
    """
    Usuario personalizado del sistema
    """
    email = models.EmailField(unique=True, verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    foto_perfil = models.ImageField(upload_to='usuarios/perfiles/', blank=True, null=True, verbose_name="Foto de Perfil")
    
    # Relación con Rol
    rol = models.ForeignKey(
        Rol,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='usuarios',
        verbose_name="Rol"
    )
    
    # Información adicional
    fecha_nacimiento = models.DateField(blank=True, null=True, verbose_name="Fecha de Nacimiento")
    biografia = models.TextField(max_length=500, blank=True, null=True, verbose_name="Biografía")
    
    # Puntos y gamificación
    puntos_totales = models.IntegerField(default=0, verbose_name="Puntos Totales")
    nivel = models.IntegerField(default=1, verbose_name="Nivel")
    
    # Control de cuenta
    cuenta_activa = models.BooleanField(default=True, verbose_name="Cuenta Activa")
    fecha_registro = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Registro")
    ultima_conexion = models.DateTimeField(blank=True, null=True, verbose_name="Última Conexión")
    
    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return self.username
    
    def actualizar_puntos(self, puntos):
        """Actualiza puntos y calcula nivel"""
        self.puntos_totales += puntos
        self.nivel = (self.puntos_totales // 1000) + 1  # Cada 1000 puntos = 1 nivel
        self.save()


# ============================================================================
# CRUD 2: RUTAS Y RECORRIDOS
# ============================================================================

class Ruta(models.Model):
    """
    Rutas de senderismo predefinidas
    """
    DIFICULTAD_CHOICES = [
        ('FACIL', 'Fácil'),
        ('MODERADO', 'Moderado'),
        ('DIFICIL', 'Difícil'),
        ('EXTREMO', 'Extremo'),
    ]
    
    nombre = models.CharField(max_length=255, verbose_name="Nombre de la Ruta")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    imagen_portada = models.ImageField(upload_to='rutas/', blank=True, null=True, verbose_name="Imagen de Portada")
    
    # Ubicación y geografía
    ubicacion = models.CharField(max_length=255, verbose_name="Ubicación")
    provincia = models.CharField(max_length=100, blank=True, null=True, verbose_name="Provincia/Departamento")
    pais = models.CharField(max_length=100, default='Colombia', verbose_name="País")
    
    # Coordenadas (puntos de inicio y fin)
    lat_inicio = models.DecimalField(max_digits=10, decimal_places=7, verbose_name="Latitud de Inicio")
    lng_inicio = models.DecimalField(max_digits=10, decimal_places=7, verbose_name="Longitud de Inicio")
    lat_fin = models.DecimalField(max_digits=10, decimal_places=7, verbose_name="Latitud de Fin")
    lng_fin = models.DecimalField(max_digits=10, decimal_places=7, verbose_name="Longitud de Fin")
    
    # Polilínea completa de la ruta
    coordenadas_ruta = models.JSONField(blank=True, null=True, verbose_name="Coordenadas de la Ruta")
    # Formato: [[lat1, lng1], [lat2, lng2], ...]
    
    # Características de la ruta
    distancia_km = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Distancia (km)")
    desnivel_metros = models.IntegerField(blank=True, null=True, verbose_name="Desnivel Acumulado (m)")
    altitud_maxima = models.IntegerField(blank=True, null=True, verbose_name="Altitud Máxima (m)")
    dificultad = models.CharField(max_length=20, choices=DIFICULTAD_CHOICES, default='MODERADO', verbose_name="Dificultad")
    tiempo_estimado_horas = models.DecimalField(max_digits=4, decimal_places=2, verbose_name="Tiempo Estimado (horas)")
    
    # Información adicional
    puntos_interes = models.TextField(blank=True, null=True, verbose_name="Puntos de Interés")
    recomendaciones = models.TextField(blank=True, null=True, verbose_name="Recomendaciones")
    mejor_epoca = models.CharField(max_length=200, blank=True, null=True, verbose_name="Mejor Época del Año")
    
    # Estadísticas
    veces_completada = models.IntegerField(default=0, verbose_name="Veces Completada")
    calificacion_promedio = models.DecimalField(max_digits=3, decimal_places=2, default=0, verbose_name="Calificación Promedio")
    
    # Control
    activa = models.BooleanField(default=True, verbose_name="Ruta Activa")
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='rutas_creadas',
        verbose_name="Creada por"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    
    class Meta:
        verbose_name = "Ruta"
        verbose_name_plural = "Rutas"
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} - {self.ubicacion}"
    
    def incrementar_contador(self):
        """Incrementa el contador de veces completada"""
        self.veces_completada += 1
        self.save()


class Recorrido(models.Model):
    """
    Recorridos/Caminatas realizadas por los usuarios con tracking GPS
    """
    ESTADO_CHOICES = [
        ('EN_PROGRESO', 'En Progreso'),
        ('COMPLETADO', 'Completado'),
        ('PAUSADO', 'Pausado'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recorridos',
        verbose_name="Usuario"
    )
    
    ruta = models.ForeignKey(
        Ruta,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recorridos_realizados',
        verbose_name="Ruta Asociada"
    )
    
    # Información básica
    titulo = models.CharField(max_length=200, verbose_name="Título del Recorrido")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    
    # Ubicación
    ubicacion = models.CharField(max_length=255, verbose_name="Ubicación")
    
    # Tracking GPS
    coordenadas_recorrido = models.JSONField(blank=True, null=True, verbose_name="Coordenadas del Recorrido")
    # Formato: [[lat1, lng1, timestamp], [lat2, lng2, timestamp], ...]
    
    # Métricas
    distancia_km = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Distancia (km)")
    duracion_segundos = models.IntegerField(default=0, verbose_name="Duración (segundos)")
    velocidad_promedio_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Velocidad Promedio (km/h)")
    calorias_quemadas = models.IntegerField(default=0, verbose_name="Calorías Quemadas (aprox)")
    pasos = models.IntegerField(default=0, verbose_name="Pasos Aproximados")
    
    # Altimetría
    altitud_minima = models.IntegerField(blank=True, null=True, verbose_name="Altitud Mínima (m)")
    altitud_maxima = models.IntegerField(blank=True, null=True, verbose_name="Altitud Máxima (m)")
    desnivel_acumulado = models.IntegerField(default=0, verbose_name="Desnivel Acumulado (m)")
    
    # Gamificación
    puntos_obtenidos = models.IntegerField(default=0, verbose_name="Puntos Obtenidos")
    
    # Estado y tiempo
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='EN_PROGRESO', verbose_name="Estado")
    fecha_inicio = models.DateTimeField(verbose_name="Fecha y Hora de Inicio")
    fecha_fin = models.DateTimeField(blank=True, null=True, verbose_name="Fecha y Hora de Fin")
    
    # Clima (opcional)
    clima = models.CharField(max_length=50, blank=True, null=True, verbose_name="Clima")
    temperatura = models.IntegerField(blank=True, null=True, verbose_name="Temperatura (°C)")
    
    # Control
    publico = models.BooleanField(default=True, verbose_name="Recorrido Público")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        verbose_name = "Recorrido"
        verbose_name_plural = "Recorridos"
        ordering = ['-fecha_inicio']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.titulo}"
    
    @property
    def duracion_formato(self):
        """Retorna la duración en formato legible (HH:MM:SS)"""
        horas = self.duracion_segundos // 3600
        minutos = (self.duracion_segundos % 3600) // 60
        segundos = self.duracion_segundos % 60
        return f"{horas:02d}:{minutos:02d}:{segundos:02d}"
    
    def calcular_puntos(self):
        """Calcula puntos basados en distancia y desnivel"""
        puntos = int(self.distancia_km * 10)  # 10 puntos por km
        puntos += int(self.desnivel_acumulado / 10)  # 1 punto cada 10m de desnivel
        self.puntos_obtenidos = puntos
        self.save()
        return puntos
    
    def finalizar_recorrido(self):
        """Marca el recorrido como completado y otorga puntos"""
        self.estado = 'COMPLETADO'
        self.fecha_fin = timezone.now()
        self.save()
        
        # Calcular y otorgar puntos
        puntos = self.calcular_puntos()
        self.usuario.actualizar_puntos(puntos)
        
        # Si está asociado a una ruta, incrementar contador
        if self.ruta:
            self.ruta.incrementar_contador()


class RutaRecorrida(models.Model):
    """
    Tabla intermedia: relación entre Usuario y Ruta
    Registra qué rutas ha completado cada usuario
    """
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rutas_completadas',
        verbose_name="Usuario"
    )
    
    ruta = models.ForeignKey(
        Ruta,
        on_delete=models.CASCADE,
        related_name='usuarios_completaron',
        verbose_name="Ruta"
    )
    
    recorrido = models.ForeignKey(
        Recorrido,
        on_delete=models.CASCADE,
        related_name='ruta_asociada',
        verbose_name="Recorrido"
    )
    
    fecha_completado = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Completado")
    calificacion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        verbose_name="Calificación (1-5)"
    )
    
    class Meta:
        verbose_name = "Ruta Completada"
        verbose_name_plural = "Rutas Completadas"
        unique_together = ['usuario', 'ruta', 'recorrido']
        ordering = ['-fecha_completado']
    
    def __str__(self):
        return f"{self.usuario.username} completó {self.ruta.nombre}"


class RutaFavorita(models.Model):
    """
    Rutas marcadas como favoritas por los usuarios
    """
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rutas_favoritas',
        verbose_name="Usuario"
    )
    
    ruta = models.ForeignKey(
        Ruta,
        on_delete=models.CASCADE,
        related_name='marcada_por_usuarios',
        verbose_name="Ruta"
    )
    
    fecha_agregado = models.DateTimeField(auto_now_add=True, verbose_name="Fecha Agregado")
    
    class Meta:
        verbose_name = "Ruta Favorita"
        verbose_name_plural = "Rutas Favoritas"
        unique_together = ['usuario', 'ruta']
        ordering = ['-fecha_agregado']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.ruta.nombre}"


# ============================================================================
# CRUD 3: PERMISOS Y ROLES
# ============================================================================

class Permiso(models.Model):
    """
    Permisos del sistema
    """
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Permiso")
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    modulo = models.CharField(max_length=50, verbose_name="Módulo")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    
    class Meta:
        verbose_name = "Permiso"
        verbose_name_plural = "Permisos"
        ordering = ['modulo', 'nombre']
    
    def __str__(self):
        return f"{self.modulo} - {self.nombre}"


class RolPermiso(models.Model):
    """
    Tabla intermedia: relación Many-to-Many entre Rol y Permiso
    """
    rol = models.ForeignKey(
        Rol,
        on_delete=models.CASCADE,
        related_name='permisos_asignados',
        verbose_name="Rol"
    )
    
    permiso = models.ForeignKey(
        Permiso,
        on_delete=models.CASCADE,
        related_name='roles_con_permiso',
        verbose_name="Permiso"
    )
    
    fecha_asignacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Asignación")
    
    class Meta:
        verbose_name = "Rol-Permiso"
        verbose_name_plural = "Roles-Permisos"
        unique_together = ['rol', 'permiso']
    
    def __str__(self):
        return f"{self.rol.nombre} - {self.permiso.nombre}"


# ============================================================================
# CRUD 4: GALERÍA
# ============================================================================

class Galeria(models.Model):
    """
    Galería de fotos asociadas a recorridos
    """
    recorrido = models.ForeignKey(
        Recorrido,
        on_delete=models.CASCADE,
        related_name='fotos',
        verbose_name="Recorrido"
    )
    
    imagen = models.ImageField(upload_to='galeria/recorridos/', verbose_name="Imagen")
    titulo = models.CharField(max_length=200, blank=True, null=True, verbose_name="Título")
    descripcion = models.TextField(max_length=500, blank=True, null=True, verbose_name="Descripción")
    
    # Ubicación de la foto
    latitud = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, verbose_name="Latitud")
    longitud = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, verbose_name="Longitud")
    
    # Metadata
    fecha_captura = models.DateTimeField(blank=True, null=True, verbose_name="Fecha de Captura")
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Subida")
    
    # Control
    es_portada = models.BooleanField(default=False, verbose_name="Usar como Portada del Recorrido")
    orden = models.IntegerField(default=0, verbose_name="Orden de Visualización")
    
    class Meta:
        verbose_name = "Foto de Galería"
        verbose_name_plural = "Galería de Fotos"
        ordering = ['recorrido', 'orden', '-fecha_captura']
    
    def __str__(self):
        return f"Foto de {self.recorrido.titulo}"


# ============================================================================
# CRUD 5: EXPERIENCIAS Y COMUNIDAD
# ============================================================================

class Experiencia(models.Model):
    """
    Publicaciones/Posts de la comunidad donde usuarios comparten experiencias
    """
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='experiencias',
        verbose_name="Usuario"
    )
    
    recorrido = models.ForeignKey(
        Recorrido,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='experiencias_compartidas',
        verbose_name="Recorrido Asociado"
    )
    
    ruta = models.ForeignKey(
        Ruta,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='experiencias_en_ruta',
        verbose_name="Ruta Asociada"
    )
    
    # Contenido
    titulo = models.CharField(max_length=200, verbose_name="Título")
    contenido = models.TextField(verbose_name="Contenido")
    imagen = models.ImageField(upload_to='experiencias/', blank=True, null=True, verbose_name="Imagen")
    
    # Interacciones
    likes = models.IntegerField(default=0, verbose_name="Likes")
    vistas = models.IntegerField(default=0, verbose_name="Vistas")
    
    # Control
    publicado = models.BooleanField(default=True, verbose_name="Publicado")
    fecha_publicacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Publicación")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    
    class Meta:
        verbose_name = "Experiencia"
        verbose_name_plural = "Experiencias"
        ordering = ['-fecha_publicacion']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.titulo}"


class Comentario(models.Model):
    """
    Comentarios en las experiencias
    """
    experiencia = models.ForeignKey(
        Experiencia,
        on_delete=models.CASCADE,
        related_name='comentarios',
        verbose_name="Experiencia"
    )
    
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comentarios_realizados',
        verbose_name="Usuario"
    )
    
    contenido = models.TextField(max_length=500, verbose_name="Contenido")
    
    # Interacciones
    likes = models.IntegerField(default=0, verbose_name="Likes")
    
    # Control
    fecha_comentario = models.DateTimeField(auto_now_add=True, verbose_name="Fecha del Comentario")
    editado = models.BooleanField(default=False, verbose_name="Editado")
    fecha_edicion = models.DateTimeField(blank=True, null=True, verbose_name="Fecha de Edición")
    
    class Meta:
        verbose_name = "Comentario"
        verbose_name_plural = "Comentarios"
        ordering = ['fecha_comentario']
    
    def __str__(self):
        return f"{self.usuario.username} comentó en {self.experiencia.titulo}"


# ============================================================================
# CRUD 6: RANKING Y ESTADÍSTICAS
# ============================================================================

class Semana(models.Model):
    """
    Períodos semanales para el sistema de ranking
    """
    numero_semana = models.IntegerField(verbose_name="Número de Semana del Año")
    anio = models.IntegerField(verbose_name="Año")
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio")
    fecha_fin = models.DateField(verbose_name="Fecha de Fin")
    activa = models.BooleanField(default=False, verbose_name="Semana Activa")
    
    class Meta:
        verbose_name = "Semana"
        verbose_name_plural = "Semanas"
        unique_together = ['numero_semana', 'anio']
        ordering = ['-anio', '-numero_semana']
    
    def __str__(self):
        return f"Semana {self.numero_semana} - {self.anio}"
    
    @classmethod
    def obtener_semana_actual(cls):
        """Obtiene o crea la semana actual"""
        hoy = timezone.now().date()
        numero_semana = hoy.isocalendar()[1]
        anio = hoy.year
        
        # Calcular inicio y fin de la semana (lunes a domingo)
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        fin_semana = inicio_semana + timedelta(days=6)
        
        semana, created = cls.objects.get_or_create(
            numero_semana=numero_semana,
            anio=anio,
            defaults={
                'fecha_inicio': inicio_semana,
                'fecha_fin': fin_semana,
                'activa': True
            }
        )
        
        return semana


class Ranking(models.Model):
    """
    Ranking semanal de usuarios
    """
    TIPO_RANKING = [
        ('SEMANAL', 'Semanal'),
        ('MENSUAL', 'Mensual'),
        ('ANUAL', 'Anual'),
        ('GLOBAL', 'Global'),
    ]
    
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rankings',
        verbose_name="Usuario"
    )
    
    semana = models.ForeignKey(
        Semana,
        on_delete=models.CASCADE,
        related_name='rankings_semana',
        verbose_name="Semana"
    )
    
    # Métricas
    puntos = models.IntegerField(default=0, verbose_name="Puntos de la Semana")
    distancia_km = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Distancia (km)")
    recorridos_completados = models.IntegerField(default=0, verbose_name="Recorridos Completados")
    tiempo_total_minutos = models.IntegerField(default=0, verbose_name="Tiempo Total (minutos)")
    
    # Posición
    posicion = models.IntegerField(verbose_name="Posición en el Ranking")
    
    # Control
    tipo = models.CharField(max_length=20, choices=TIPO_RANKING, default='SEMANAL', verbose_name="Tipo de Ranking")
    fecha_calculo = models.DateTimeField(auto_now=True, verbose_name="Fecha de Cálculo")
    
    class Meta:
        verbose_name = "Ranking"
        verbose_name_plural = "Rankings"
        unique_together = ['usuario', 'semana', 'tipo']
        ordering = ['semana', 'posicion']
    
    def __str__(self):
        return f"#{self.posicion} - {self.usuario.username} - Semana {self.semana.numero_semana}"


class Estadistica(models.Model):
    """
    Estadísticas acumuladas del usuario
    """
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='estadisticas',
        verbose_name="Usuario"
    )
    
    # Totales acumulados
    total_recorridos = models.IntegerField(default=0, verbose_name="Total de Recorridos")
    total_distancia_km = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Distancia Total (km)")
    total_tiempo_minutos = models.IntegerField(default=0, verbose_name="Tiempo Total (minutos)")
    total_desnivel_metros = models.IntegerField(default=0, verbose_name="Desnivel Total Acumulado (m)")
    total_calorias = models.IntegerField(default=0, verbose_name="Calorías Totales Quemadas")
    
    # Récords personales
    recorrido_mas_largo_km = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Recorrido Más Largo (km)")
    mayor_desnivel_metros = models.IntegerField(default=0, verbose_name="Mayor Desnivel en un Recorrido (m)")
    mejor_velocidad_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Mejor Velocidad (km/h)")
    
    # Rutas
    rutas_completadas = models.IntegerField(default=0, verbose_name="Rutas Diferentes Completadas")
    rutas_favoritas_count = models.IntegerField(default=0, verbose_name="Rutas Marcadas como Favoritas")
    
    # Actividad
    dias_activos = models.IntegerField(default=0, verbose_name="Días Activos")
    racha_actual = models.IntegerField(default=0, verbose_name="Racha Actual (días consecutivos)")
    racha_maxima = models.IntegerField(default=0, verbose_name="Racha Máxima")
    
    # Comunidad
    experiencias_publicadas = models.IntegerField(default=0, verbose_name="Experiencias Publicadas")
    comentarios_realizados = models.IntegerField(default=0, verbose_name="Comentarios Realizados")
    likes_recibidos = models.IntegerField(default=0, verbose_name="Likes Recibidos")
    
    # Control
    ultima_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    
    class Meta:
        verbose_name = "Estadística de Usuario"
        verbose_name_plural = "Estadísticas de Usuarios"
    
    def __str__(self):
        return f"Estadísticas de {self.usuario.username}"
    
    def actualizar_desde_recorrido(self, recorrido):
        """Actualiza estadísticas con un nuevo recorrido"""
        self.total_recorridos += 1
        self.total_distancia_km += recorrido.distancia_km
        self.total_tiempo_minutos += recorrido.duracion_segundos // 60
        self.total_desnivel_metros += recorrido.desnivel_acumulado
        self.total_calorias += recorrido.calorias_quemadas
        
        # Actualizar récords
        if recorrido.distancia_km > self.recorrido_mas_largo_km:
            self.recorrido_mas_largo_km = recorrido.distancia_km
        
        if recorrido.desnivel_acumulado > self.mayor_desnivel_metros:
            self.mayor_desnivel_metros = recorrido.desnivel_acumulado
        
        if recorrido.velocidad_promedio_kmh > self.mejor_velocidad_kmh:
            self.mejor_velocidad_kmh = recorrido.velocidad_promedio_kmh
        
        self.save()


# ============================================================================
# SEÑALES (SIGNALS)
# ============================================================================

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Usuario)
def crear_estadisticas_usuario(sender, instance, created, **kwargs):
    """Crea estadísticas cuando se crea un nuevo usuario"""
    if created:
        Estadistica.objects.create(usuario=instance)

@receiver(post_save, sender=Recorrido)
def actualizar_estadisticas_recorrido(sender, instance, created, **kwargs):
    """Actualiza estadísticas cuando se completa un recorrido"""
    if instance.estado == 'COMPLETADO':
        estadisticas, created = Estadistica.objects.get_or_create(usuario=instance.usuario)
        estadisticas.actualizar_desde_recorrido(instance)