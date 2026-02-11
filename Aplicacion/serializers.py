from rest_framework import serializers
from .models import (
    UsuarioPersonalizado, UserProfile, Ruta, UserRutaFavorita, RutaRecorrida,
    Walk, RankingSemanal, Publicacion, Comentario,
    HistorialJuegoTrivia, EstadisticasUsuarioTrivia
)

# USUARIO
class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = UsuarioPersonalizado
        fields = ('id', 'username', 'email', 'first_name', 'last_name')
        read_only_fields = ('id',)


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='usuario.username', read_only=True)  # ← Correcto ahora

    class Meta:
        model = UserProfile
        fields = (
            'username',
            'total_puntos',
            'puntos_mensuales',
            'puntos_semanales',
            'distancia_total_km',
            'dias_activos',
            'ultima_actividad'
        )
        read_only_fields = fields

# RUTAS
class RutaSerializer(serializers.ModelSerializer):
    creada_por = UsuarioSerializer(read_only=True)

    class Meta:
        model = Ruta
        fields = (
            'id',
            'nombre_ruta',
            'descripcion',
            'imagen',
            'longitud',
            'coordenadas_ruta',
            'dificultad',
            'duracion_estimada',
            'ubicacion_inicio',
            'ubicacion_fin',
            'ubicacion',
            'puntos_interes',
            'vistas',
            'creada_por',
        )
        read_only_fields = ('id', 'vistas', 'creada_por')


class UserRutaFavoritaSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)
    ruta = RutaSerializer(read_only=True)

    class Meta:
        model = UserRutaFavorita
        fields = ('usuario', 'ruta', 'fecha_agregado')
        read_only_fields = fields


class RutaRecorridaSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)
    ruta = RutaSerializer(read_only=True)

    class Meta:
        model = RutaRecorrida
        fields = ('usuario', 'ruta', 'fecha')
        read_only_fields = fields

# CAMINATAS / TRACKING
class WalkSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)

    class Meta:
        model = Walk
        fields = (
            'id',
            'titulo',
            'usuario',
            'localizacion',
            'fecha',
            'distancia_km',
            'duracion_segundos',
            'puntos_caminata',
            'image',
            'en_progreso',
            'fecha_inicio',
            'coordenadas_recorrido',
        )
        read_only_fields = ('id', 'usuario', 'fecha')


class RankingSemanalSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)

    class Meta:
        model = RankingSemanal
        fields = (
            'usuario',
            'semana_inicio',
            'semana_fin',
            'puntos_semana',
            'distancia_semana',
            'posicion'
        )
        read_only_fields = fields

# COMUNIDAD
class ComentarioSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)

    class Meta:
        model = Comentario
        fields = ('id', 'usuario', 'texto', 'fecha')
        read_only_fields = ('id', 'usuario', 'fecha')


class PublicacionSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)
    ruta = RutaSerializer(read_only=True)
    comentarios = ComentarioSerializer(many=True, read_only=True)

    class Meta:
        model = Publicacion
        fields = (
            'id',
            'usuario',
            'ruta',
            'texto',  # ← CAMBIADO de "comentario" a "texto"
            'imagen',
            'fecha_publicacion',
            'comentarios'
        )
        read_only_fields = ('id', 'usuario', 'fecha_publicacion')

# TRIVIA / JUEGOS
class HistorialJuegoTriviaSerializer(serializers.ModelSerializer):
    usuario = UsuarioSerializer(read_only=True)
    porcentaje_acierto = serializers.ReadOnlyField()
    calificacion = serializers.ReadOnlyField()
    categoria_display = serializers.CharField(
        source='get_categoria_display',
        read_only=True
    )

    class Meta:
        model = HistorialJuegoTrivia
        fields = (
            'id',
            'usuario',
            'categoria',
            'categoria_display',
            'puntos',
            'respuestas_correctas',
            'respuestas_incorrectas',
            'fecha_juego',
            'duracion_segundos',
            'porcentaje_acierto',
            'calificacion'
        )
        read_only_fields = (
            'id',
            'usuario',
            'fecha_juego',
            'porcentaje_acierto',
            'calificacion'
        )


class GuardarJuegoSerializer(serializers.Serializer):
    categoria = serializers.ChoiceField(
        choices=HistorialJuegoTrivia.CATEGORIAS_CHOICES
    )
    respuestas_correctas = serializers.IntegerField(min_value=0, max_value=5)
    respuestas_incorrectas = serializers.IntegerField(min_value=0, max_value=5)
    duracion_segundos = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, data):
        total = data['respuestas_correctas'] + data['respuestas_incorrectas']
        if total > 5:
            raise serializers.ValidationError(
                "El total de respuestas no puede exceder 5"
            )
        return data


class EstadisticasUsuarioTriviaSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source='usuario.username',
        read_only=True
    )
    promedio_puntos = serializers.ReadOnlyField()
    tasa_acierto_global = serializers.ReadOnlyField()
    categoria_favorita_display = serializers.SerializerMethodField()

    class Meta:
        model = EstadisticasUsuarioTrivia
        fields = (
            'id',
            'username',
            'total_juegos',
            'total_puntos',
            'mejor_puntaje',
            'categoria_favorita',
            'categoria_favorita_display',
            'total_correctas',
            'total_incorrectas',
            'promedio_puntos',
            'tasa_acierto_global',
            'ultima_actualizacion'
        )
        read_only_fields = fields

    def get_categoria_favorita_display(self, obj):
        if not obj.categoria_favorita:
            return None
        return dict(
            HistorialJuegoTrivia.CATEGORIAS_CHOICES
        ).get(obj.categoria_favorita)

# RANKING SIMPLE
class RankingSerializer(serializers.Serializer):
    posicion = serializers.IntegerField()
    username = serializers.CharField()
    total_puntos = serializers.IntegerField()
    total_juegos = serializers.IntegerField()
    mejor_puntaje = serializers.IntegerField()
    promedio_puntos = serializers.FloatField()