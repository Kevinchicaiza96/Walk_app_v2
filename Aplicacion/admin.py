from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Usuario, Rol, Permiso, RolPermiso,
    Ruta, Recorrido, RutaRecorrida, RutaFavorita,
    Galeria, Experiencia, Comentario,
    Semana, Ranking, Estadistica
)


# ============================================================================
# ADMIN PARA USUARIO
# ============================================================================

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'rol', 'puntos_totales', 'nivel', 'cuenta_activa', 'fecha_registro')
    list_filter = ('rol', 'cuenta_activa', 'is_staff', 'is_superuser', 'fecha_registro')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-fecha_registro',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {
            'fields': ('telefono', 'foto_perfil', 'fecha_nacimiento', 'biografia')
        }),
        ('Rol y Permisos', {
            'fields': ('rol',)
        }),
        ('Gamificación', {
            'fields': ('puntos_totales', 'nivel')
        }),
        ('Estado de Cuenta', {
            'fields': ('cuenta_activa', 'ultima_conexion')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información Adicional', {
            'fields': ('email', 'rol', 'telefono')
        }),
    )


# ============================================================================
# ADMIN PARA ROLES Y PERMISOS
# ============================================================================

@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'activo', 'fecha_creacion')
    list_filter = ('activo', 'fecha_creacion')
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Permiso)
class PermisoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'codigo', 'modulo', 'activo')
    list_filter = ('modulo', 'activo')
    search_fields = ('nombre', 'codigo', 'descripcion')
    ordering = ('modulo', 'nombre')


@admin.register(RolPermiso)
class RolPermisoAdmin(admin.ModelAdmin):
    list_display = ('rol', 'permiso', 'fecha_asignacion')
    list_filter = ('rol', 'fecha_asignacion')
    search_fields = ('rol__nombre', 'permiso__nombre')
    ordering = ('rol', 'permiso')


# ============================================================================
# ADMIN PARA RUTAS
# ============================================================================

@admin.register(Ruta)
class RutaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ubicacion', 'distancia_km', 'dificultad', 'veces_completada', 'activa', 'fecha_creacion')
    list_filter = ('dificultad', 'activa', 'provincia', 'pais', 'fecha_creacion')
    search_fields = ('nombre', 'ubicacion', 'descripcion')
    ordering = ('-fecha_creacion',)
    readonly_fields = ('veces_completada', 'calificacion_promedio', 'fecha_creacion', 'fecha_actualizacion')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'descripcion', 'imagen_portada', 'activa')
        }),
        ('Ubicación', {
            'fields': ('ubicacion', 'provincia', 'pais')
        }),
        ('Coordenadas', {
            'fields': ('lat_inicio', 'lng_inicio', 'lat_fin', 'lng_fin', 'coordenadas_ruta')
        }),
        ('Características', {
            'fields': ('distancia_km', 'desnivel_metros', 'altitud_maxima', 'dificultad', 'tiempo_estimado_horas')
        }),
        ('Información Adicional', {
            'fields': ('puntos_interes', 'recomendaciones', 'mejor_epoca')
        }),
        ('Estadísticas', {
            'fields': ('veces_completada', 'calificacion_promedio', 'creada_por')
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


# ============================================================================
# ADMIN PARA RECORRIDOS
# ============================================================================

@admin.register(Recorrido)
class RecorridoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'usuario', 'ruta', 'distancia_km', 'puntos_obtenidos', 'estado', 'fecha_inicio')
    list_filter = ('estado', 'publico', 'fecha_inicio')
    search_fields = ('titulo', 'usuario__username', 'ruta__nombre', 'ubicacion')
    ordering = ('-fecha_inicio',)
    readonly_fields = ('puntos_obtenidos', 'fecha_creacion')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('usuario', 'ruta', 'titulo', 'descripcion', 'ubicacion')
        }),
        ('Tracking GPS', {
            'fields': ('coordenadas_recorrido',)
        }),
        ('Métricas', {
            'fields': ('distancia_km', 'duracion_segundos', 'velocidad_promedio_kmh', 'calorias_quemadas', 'pasos')
        }),
        ('Altimetría', {
            'fields': ('altitud_minima', 'altitud_maxima', 'desnivel_acumulado')
        }),
        ('Estado y Tiempo', {
            'fields': ('estado', 'fecha_inicio', 'fecha_fin')
        }),
        ('Clima', {
            'fields': ('clima', 'temperatura'),
            'classes': ('collapse',)
        }),
        ('Gamificación y Control', {
            'fields': ('puntos_obtenidos', 'publico', 'fecha_creacion')
        }),
    )


@admin.register(RutaRecorrida)
class RutaRecorridaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'ruta', 'fecha_completado', 'calificacion')
    list_filter = ('calificacion', 'fecha_completado')
    search_fields = ('usuario__username', 'ruta__nombre')
    ordering = ('-fecha_completado',)


@admin.register(RutaFavorita)
class RutaFavoritaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'ruta', 'fecha_agregado')
    list_filter = ('fecha_agregado',)
    search_fields = ('usuario__username', 'ruta__nombre')
    ordering = ('-fecha_agregado',)


# ============================================================================
# ADMIN PARA GALERÍA
# ============================================================================

@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
    list_display = ('recorrido', 'titulo', 'es_portada', 'orden', 'fecha_captura', 'fecha_subida')
    list_filter = ('es_portada', 'fecha_captura', 'fecha_subida')
    search_fields = ('titulo', 'descripcion', 'recorrido__titulo')
    ordering = ('recorrido', 'orden', '-fecha_captura')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('recorrido', 'imagen', 'titulo', 'descripcion')
        }),
        ('Ubicación', {
            'fields': ('latitud', 'longitud')
        }),
        ('Configuración', {
            'fields': ('es_portada', 'orden')
        }),
        ('Fechas', {
            'fields': ('fecha_captura', 'fecha_subida'),
            'classes': ('collapse',)
        }),
    )


# ============================================================================
# ADMIN PARA EXPERIENCIAS Y COMUNIDAD
# ============================================================================

@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'usuario', 'recorrido', 'ruta', 'likes', 'vistas', 'publicado', 'fecha_publicacion')
    list_filter = ('publicado', 'fecha_publicacion')
    search_fields = ('titulo', 'contenido', 'usuario__username')
    ordering = ('-fecha_publicacion',)
    readonly_fields = ('likes', 'vistas', 'fecha_publicacion', 'fecha_actualizacion')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('usuario', 'recorrido', 'ruta', 'titulo', 'contenido', 'imagen')
        }),
        ('Interacciones', {
            'fields': ('likes', 'vistas')
        }),
        ('Estado', {
            'fields': ('publicado', 'fecha_publicacion', 'fecha_actualizacion')
        }),
    )


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'experiencia', 'contenido_corto', 'likes', 'editado', 'fecha_comentario')
    list_filter = ('editado', 'fecha_comentario')
    search_fields = ('contenido', 'usuario__username', 'experiencia__titulo')
    ordering = ('-fecha_comentario',)
    readonly_fields = ('fecha_comentario', 'fecha_edicion')
    
    def contenido_corto(self, obj):
        return obj.contenido[:50] + '...' if len(obj.contenido) > 50 else obj.contenido
    contenido_corto.short_description = 'Contenido'


# ============================================================================
# ADMIN PARA RANKING Y ESTADÍSTICAS
# ============================================================================

@admin.register(Semana)
class SemanaAdmin(admin.ModelAdmin):
    list_display = ('numero_semana', 'anio', 'fecha_inicio', 'fecha_fin', 'activa')
    list_filter = ('activa', 'anio')
    ordering = ('-anio', '-numero_semana')
    
    fieldsets = (
        ('Información de la Semana', {
            'fields': ('numero_semana', 'anio', 'fecha_inicio', 'fecha_fin', 'activa')
        }),
    )


@admin.register(Ranking)
class RankingAdmin(admin.ModelAdmin):
    list_display = ('posicion', 'usuario', 'semana', 'tipo', 'puntos', 'distancia_km', 'recorridos_completados')
    list_filter = ('tipo', 'semana__anio', 'fecha_calculo')
    search_fields = ('usuario__username',)
    ordering = ('semana', 'posicion')
    readonly_fields = ('fecha_calculo',)
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('usuario', 'semana', 'tipo', 'posicion')
        }),
        ('Métricas', {
            'fields': ('puntos', 'distancia_km', 'recorridos_completados', 'tiempo_total_minutos')
        }),
        ('Control', {
            'fields': ('fecha_calculo',)
        }),
    )


@admin.register(Estadistica)
class EstadisticaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'total_recorridos', 'total_distancia_km', 'rutas_completadas', 'dias_activos', 'racha_actual')
    search_fields = ('usuario__username',)
    ordering = ('-total_distancia_km',)
    readonly_fields = ('ultima_actualizacion',)
    
    fieldsets = (
        ('Usuario', {
            'fields': ('usuario',)
        }),
        ('Totales Acumulados', {
            'fields': ('total_recorridos', 'total_distancia_km', 'total_tiempo_minutos', 'total_desnivel_metros', 'total_calorias')
        }),
        ('Récords Personales', {
            'fields': ('recorrido_mas_largo_km', 'mayor_desnivel_metros', 'mejor_velocidad_kmh')
        }),
        ('Rutas', {
            'fields': ('rutas_completadas', 'rutas_favoritas_count')
        }),
        ('Actividad', {
            'fields': ('dias_activos', 'racha_actual', 'racha_maxima')
        }),
        ('Comunidad', {
            'fields': ('experiencias_publicadas', 'comentarios_realizados', 'likes_recibidos')
        }),
        ('Control', {
            'fields': ('ultima_actualizacion',),
            'classes': ('collapse',)
        }),
    )


# ============================================================================
# CONFIGURACIÓN ADICIONAL DEL ADMIN
# ============================================================================

# Personalizar el título del admin
admin.site.site_header = "Walk App - Administración"
admin.site.site_title = "Walk App Admin"
admin.site.index_title = "Panel de Administración"