from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('Aplicacion', '0004_ruta_elevacion_metros_ruta_lat_fin_ruta_lat_inicio_and_more'),
    ]

    operations = [
        # Agrega columna texto a Publicacion si no existe
        migrations.RunSQL(
            sql="""
                ALTER TABLE Aplicacion_publicacion 
                ADD COLUMN IF NOT EXISTS texto LONGTEXT NOT NULL DEFAULT '';
            """,
            reverse_sql="""
                ALTER TABLE Aplicacion_publicacion 
                DROP COLUMN IF EXISTS texto;
            """
        ),
        
        # Crea tabla UserProfile si no existe
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS Aplicacion_userprofile (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    total_puntos INT DEFAULT 0,
                    puntos_mensuales INT DEFAULT 0,
                    puntos_semanales INT DEFAULT 0,
                    distancia_total_km FLOAT DEFAULT 0,
                    dias_activos INT DEFAULT 0,
                    ultima_actividad DATE NULL,
                    usuario_id INT NOT NULL UNIQUE,
                    CONSTRAINT fk_userprofile_usuario 
                    FOREIGN KEY (usuario_id) 
                    REFERENCES Aplicacion_usuariopersonalizado(id) 
                    ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            reverse_sql="DROP TABLE IF EXISTS Aplicacion_userprofile;"
        ),
    ]