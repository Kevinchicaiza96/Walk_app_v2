from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, Ruta, Experiencia, Comentario


# ============================================================================
# FORMULARIOS DE USUARIO
# ============================================================================

class RegistroUsuarioForms(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Nombre de usuario'
        self.fields['email'].label = 'Correo electrónico'
        self.fields['password1'].label = 'Contraseña'
        self.fields['password2'].label = 'Confirmar contraseña'


class LoginForm(forms.Form):
    username = forms.CharField(label='Nombre de usuario', max_length=100)
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)


# ============================================================================
# FORMULARIO DE RUTA
# ============================================================================

class RutaForm(forms.ModelForm):
    class Meta:
        model = Ruta
        fields = [
            'nombre',  # CAMBIO: nombre_ruta -> nombre
            'descripcion',
            'imagen_portada',  # CAMBIO: imagen -> imagen_portada
            'distancia_km',  # CAMBIO: longitud -> distancia_km
            'dificultad',
            'tiempo_estimado_horas',  # CAMBIO: duracion_estimada -> tiempo_estimado_horas
            'ubicacion',
            'provincia',
            'lat_inicio',
            'lng_inicio',
            'lat_fin',
            'lng_fin',
            'puntos_interes',
            'coordenadas_ruta',
            'desnivel_metros',
            'altitud_maxima',
            'recomendaciones',
            'mejor_epoca',
        ]
        
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Sendero Alto de San Miguel'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe la ruta, qué pueden esperar los excursionistas...'
            }),
            'distancia_km': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 5.5',
                'step': '0.1',
                'min': '0'
            }),
            'dificultad': forms.Select(attrs={
                'class': 'form-control'
            }),
            'tiempo_estimado_horas': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 2.5',
                'step': '0.5',
                'min': '0'
            }),
            'ubicacion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Popayán, Parque Caldas'
            }),
            'provincia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Cauca'
            }),
            'lat_inicio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 2.443567',
                'step': '0.0000001'
            }),
            'lng_inicio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: -76.605892',
                'step': '0.0000001'
            }),
            'lat_fin': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 2.445678',
                'step': '0.0000001'
            }),
            'lng_fin': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: -76.607123',
                'step': '0.0000001'
            }),
            'desnivel_metros': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 250',
                'min': '0'
            }),
            'altitud_maxima': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1850',
                'min': '0'
            }),
            'puntos_interes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Ej: Pueblo Patojo, El Morro, Zona de camping...'
            }),
            'recomendaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Ej: Llevar suficiente agua, usar protector solar...'
            }),
            'mejor_epoca': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Junio a Septiembre (temporada seca)'
            }),
            'imagen_portada': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
            'coordenadas_ruta': forms.HiddenInput(attrs={
                'id': 'id_coordenadas_ruta'
            }),
        }
        
        labels = {
            'nombre': 'Nombre de la Ruta',
            'descripcion': 'Descripción',
            'imagen_portada': 'Imagen de la Ruta',
            'distancia_km': 'Distancia (km)',
            'dificultad': 'Dificultad',
            'tiempo_estimado_horas': 'Tiempo Estimado (horas)',
            'ubicacion': 'Ubicación',
            'provincia': 'Provincia/Departamento',
            'lat_inicio': 'Latitud de Inicio',
            'lng_inicio': 'Longitud de Inicio',
            'lat_fin': 'Latitud de Fin',
            'lng_fin': 'Longitud de Fin',
            'desnivel_metros': 'Desnivel Acumulado (metros)',
            'altitud_maxima': 'Altitud Máxima (metros)',
            'puntos_interes': 'Puntos de Interés',
            'recomendaciones': 'Recomendaciones',
            'mejor_epoca': 'Mejor Época del Año',
            'coordenadas_ruta': 'Coordenadas de la Ruta',
        }


# ============================================================================
# FORMULARIOS DE COMUNIDAD
# ============================================================================

class PublicacionForm(forms.ModelForm):
    """
    Formulario para Experiencias (antes Publicaciones)
    Mantiene el nombre PublicacionForm para compatibilidad con views.py
    """
    class Meta:
        model = Experiencia  # CAMBIO: Publicacion -> Experiencia
        fields = ['ruta', 'titulo', 'contenido', 'imagen']  # CAMBIO: texto -> contenido, agregado titulo
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de tu experiencia...'
            }),
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Comparte tu experiencia...'
            }),
            'ruta': forms.Select(attrs={
                'class': 'form-control'
            }),
            'imagen': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
        }
        labels = {
            'ruta': 'Ruta Asociada (opcional)',
            'titulo': 'Título',
            'contenido': 'Contenido',
            'imagen': 'Imagen',
        }


class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['contenido']  # CAMBIO: texto -> contenido
        widgets = {
            'contenido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Añadir un comentario...'
            }),
        }
        labels = {
            'contenido': 'Comentario',
        }


# ============================================================================
# FORMULARIO DE PERFIL DE USUARIO
# ============================================================================

class UsuarioUpdateForm(forms.ModelForm):
    """Formulario para actualizar datos del usuario"""
    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'telefono', 'foto_perfil', 'biografia', 'fecha_nacimiento']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellido'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+57 300 123 4567'
            }),
            'biografia': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Cuéntanos sobre ti...'
            }),
            'fecha_nacimiento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'foto_perfil': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
        }
        labels = {
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'biografia': 'Biografía',
            'fecha_nacimiento': 'Fecha de Nacimiento',
            'foto_perfil': 'Foto de Perfil',
        }