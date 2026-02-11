// trivia-final.js - Pantalla final con guardado de datos

// Función para obtener cookie CSRF
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Función para guardar resultados en la base de datos
async function guardarResultados(datosJuego) {
    const csrftoken = getCookie('csrftoken');
    
    console.log('📤 Enviando datos:', datosJuego); // Debug
    
    try {
        const response = await fetch('/api/guardar-resultado/', {  // ← SIN /trivia/
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify(datosJuego)
        });
        
        console.log('📡 Response status:', response.status); // Debug
        
        const data = await response.json();
        console.log('📥 Response data:', data); // Debug
        
        if (data.success) {
            console.log('✅ Resultados guardados exitosamente');
            if (data.calificacion) {
                console.log(`Calificación: ${data.calificacion}`);
            }
            return true;
        } else {
            console.error('❌ Error al guardar:', data.error);
            return false;
        }
    } catch (error) {
        console.error('❌ Error de conexión:', error);
        return false;
    }
}

// Cargar datos del juego
window.addEventListener('DOMContentLoaded', async () => {
    // Obtener datos del localStorage
    const nombre = localStorage.getItem('nombre') || 'Explorador';
    const puntos = parseInt(localStorage.getItem('puntos')) || 0;
    const acertadas = parseInt(localStorage.getItem('acertadas')) || 0;
    const incorrectas = parseInt(localStorage.getItem('incorrectas')) || 0;
    const categoria = localStorage.getItem('categoria') || 'rutas';
    const tiempoInicio = localStorage.getItem('tiempoInicio');
    
    // Calcular duración en segundos
    let duracionSegundos = null;
    if (tiempoInicio) {
        const tiempoFinal = Date.now();
        duracionSegundos = Math.floor((tiempoFinal - parseInt(tiempoInicio)) / 1000);
    }
    
    // Actualizar interfaz
    document.getElementById('nombre-jugador').textContent = nombre;
    document.getElementById('nombre').textContent = nombre;
    document.getElementById('puntos').textContent = puntos;
    document.getElementById('puntaje-final').textContent = `${puntos} Puntos`;
    document.getElementById('total-acertadas').textContent = acertadas;
    document.getElementById('total-no-acertadas').textContent = incorrectas;
    
    // Preparar datos para enviar
    const datosJuego = {
        categoria: categoria,
        puntos: puntos,
        respuestas_correctas: acertadas,
        respuestas_incorrectas: incorrectas,
        duracion_segundos: duracionSegundos
    };
    
    // Guardar en la base de datos
    await guardarResultados(datosJuego);
    
    // Botón para volver a jugar
    const btnComenzar = document.getElementById('btn-comenzar');
    btnComenzar.addEventListener('click', () => {
        const url = btnComenzar.dataset.url;
        
        // Limpiar datos del juego anterior pero mantener el nombre
        localStorage.removeItem('puntos');
        localStorage.removeItem('acertadas');
        localStorage.removeItem('incorrectas');
        localStorage.removeItem('categoria');
        localStorage.removeItem('tiempoInicio');
        
        window.location.href = url;
    });
});