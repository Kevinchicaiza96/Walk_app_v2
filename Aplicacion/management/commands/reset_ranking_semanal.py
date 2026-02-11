# Archivo: management/commands/reset_ranking_semanal.py
# Ubicación: apps/walk/management/commands/reset_ranking_semanal.py

from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.walk.models import UserProfile, RankingSemanal
from datetime import timedelta

class Command(BaseCommand):
    help = 'Resetea el ranking semanal cada lunes a las 00:00'
    
    def handle(self, *args, **kwargs):
        now = timezone.now()
        
        # Calcular inicio y fin de la semana pasada
        start_of_last_week = now - timedelta(days=now.weekday() + 7)
        end_of_last_week = start_of_last_week + timedelta(days=6)
        
        self.stdout.write(self.style.WARNING(
            f'Reseteando ranking semanal del {start_of_last_week.date()} al {end_of_last_week.date()}'
        ))
        
        # Guardar snapshot del ranking de la semana pasada
        usuarios = UserProfile.objects.all().order_by('-puntos_semanales')
        
        for idx, usuario in enumerate(usuarios, 1):
            if usuario.puntos_semanales > 0:  # Solo guardar usuarios que tuvieron actividad
                RankingSemanal.objects.create(
                    usuario=usuario.user,
                    semana_inicio=start_of_last_week.date(),
                    semana_fin=end_of_last_week.date(),
                    puntos_semana=usuario.puntos_semanales,
                    distancia_semana=usuario.distancia_total_km,
                    posicion=idx
                )
                
                self.stdout.write(
                    f'  {idx}. {usuario.user.username}: {usuario.puntos_semanales} pts'
                )
        
        # Resetear puntos semanales de TODOS los usuarios
        UserProfile.objects.all().update(puntos_semanales=0)
        
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Ranking semanal reseteado exitosamente'
        ))
        self.stdout.write(self.style.SUCCESS(
            f'   Total usuarios guardados: {usuarios.filter(puntos_semanales__gt=0).count()}'
        ))


# ================================
# INSTRUCCIONES DE USO
# ================================
"""
1. Crear la estructura de carpetas:
   apps/walk/management/
   apps/walk/management/__init__.py
   apps/walk/management/commands/
   apps/walk/management/commands/__init__.py
   apps/walk/management/commands/reset_ranking_semanal.py

2. Ejecutar manualmente:
   python manage.py reset_ranking_semanal

3. Automatizar con cron (Linux/Mac) - ejecutar cada lunes a las 00:00:
   
   Abrir crontab:
   $ crontab -e
   
   Agregar esta línea:
   0 0 * * 1 cd /ruta/a/tu/proyecto && /ruta/a/tu/venv/bin/python manage.py reset_ranking_semanal
   
   Ejemplo específico:
   0 0 * * 1 cd /home/usuario/walk_app && /home/usuario/venv/bin/python manage.py reset_ranking_semanal

4. Automatizar con Task Scheduler (Windows):
   
   a) Crear archivo .bat:
      cd C:\ruta\a\tu\proyecto
      C:\ruta\a\tu\venv\Scripts\python.exe manage.py reset_ranking_semanal
   
   b) Abrir "Programador de tareas"
   c) Crear tarea básica
   d) Configurar para ejecutar cada lunes a las 00:00
   e) Seleccionar el archivo .bat

5. Alternativa: Usar django-crontab (Recomendado)
   
   pip install django-crontab
   
   En settings.py:
   INSTALLED_APPS = [
       ...
       'django_crontab',
   ]
   
   CRONJOBS = [
       ('0 0 * * 1', 'django.core.management.call_command', ['reset_ranking_semanal']),
   ]
   
   Activar:
   python manage.py crontab add
   
   Ver crons activos:
   python manage.py crontab show
   
   Desactivar:
   python manage.py crontab remove

6. Para producción (recomendado): Usar Celery Beat
   
   pip install celery redis
   
   En tasks.py:
   from celery import shared_task
   from django.core.management import call_command
   
   @shared_task
   def reset_ranking_semanal_task():
       call_command('reset_ranking_semanal')
   
   En celery.py:
   from celery.schedules import crontab
   
   app.conf.beat_schedule = {
       'reset-ranking-semanal': {
           'task': 'apps.walk.tasks.reset_ranking_semanal_task',
           'schedule': crontab(hour=0, minute=0, day_of_week=1),
       },
   }
"""