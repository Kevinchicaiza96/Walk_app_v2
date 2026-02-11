/**
 * SISTEMA DE RASTREO GPS EN TIEMPO REAL
 * Usar este código en tu vista de "Iniciar Caminata" o "Crear Ruta"
 */

let watchId = null;
let lastPosition = null;
let walkId = null; // ID de la caminata actual (obtenerlo al crear la Walk en backend)
let totalDistanciaMetros = 0;

// ================================
// FUNCIÓN PARA INICIAR EL RASTREO GPS
// ================================
function iniciarRastreoGPS(currentWalkId) {
  walkId = currentWalkId;
  
  if (!navigator.geolocation) {
    alert('Tu navegador no soporta geolocalización');
    return;
  }
  
  console.log('🚀 Iniciando rastreo GPS...');
  
  // Opciones de geolocalización
  const options = {
    enableHighAccuracy: true, // GPS de alta precisión
    timeout: 10000,           // Timeout de 10 segundos
    maximumAge: 0             // No usar posiciones cacheadas
  };
  
  // Iniciar el rastreo continuo
  watchId = navigator.geolocation.watchPosition(
    onSuccessGPS,
    onErrorGPS,
    options
  );
  
  console.log('✅ Rastreo GPS iniciado. Watch ID:', watchId);
}

// ================================
// CALLBACK: CUANDO SE OBTIENE UNA NUEVA POSICIÓN
// ================================
function onSuccessGPS(position) {
  const lat = position.coords.latitude;
  const lng = position.coords.longitude;
  const accuracy = position.coords.accuracy; // Precisión en metros
  
  console.log(`📍 Nueva posición: ${lat}, ${lng} (precisión: ${accuracy}m)`);
  
  // Si es la primera posición, solo guardarla
  if (!lastPosition) {
    lastPosition = { lat, lng };
    return;
  }
  
  // Calcular distancia desde la última posición (usando fórmula de Haversine)
  const distanciaMetros = calcularDistancia(
    lastPosition.lat, lastPosition.lng,
    lat, lng
  );
  
  console.log(`📏 Distancia recorrida: ${distanciaMetros.toFixed(2)} metros`);
  
  // Solo enviar si se movió más de 5 metros (para evitar ruido del GPS)
  if (distanciaMetros >= 5) {
    totalDistanciaMetros += distanciaMetros;
    
    // Enviar al backend
    enviarPosicionGPS(lat, lng, distanciaMetros, walkId);
    
    // Actualizar última posición
    lastPosition = { lat, lng };
    
    // OPCIONAL: Actualizar UI local
    actualizarUILocal(distanciaMetros);
  }
}

// ================================
// CALLBACK: CUANDO HAY UN ERROR EN EL GPS
// ================================
function onErrorGPS(error) {
  console.error('❌ Error GPS:', error);
  
  switch(error.code) {
    case error.PERMISSION_DENIED:
      alert('Debes permitir el acceso a tu ubicación para usar esta función');
      break;
    case error.POSITION_UNAVAILABLE:
      console.warn('Posición no disponible. Reintentando...');
      break;
    case error.TIMEOUT:
      console.warn('Timeout al obtener posición. Reintentando...');
      break;
  }
}

// ================================
// CALCULAR DISTANCIA ENTRE DOS PUNTOS (HAVERSINE)
// ================================
function calcularDistancia(lat1, lon1, lat2, lon2) {
  const R = 6371e3; // Radio de la Tierra en metros
  const φ1 = lat1 * Math.PI / 180;
  const φ2 = lat2 * Math.PI / 180;
  const Δφ = (lat2 - lat1) * Math.PI / 180;
  const Δλ = (lon2 - lon1) * Math.PI / 180;
  
  const a = Math.sin(Δφ/2) * Math.sin(Δφ/2) +
            Math.cos(φ1) * Math.cos(φ2) *
            Math.sin(Δλ/2) * Math.sin(Δλ/2);
  
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
  
  return R * c; // Distancia en metros
}

// ================================
// ENVIAR POSICIÓN AL BACKEND (API)
// ================================
function enviarPosicionGPS(lat, lng, distanciaMetros, walkId) {
  fetch('/api/actualizar-posicion/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: JSON.stringify({
      lat: lat,
      lng: lng,
      distancia_metros: distanciaMetros,
      walk_id: walkId
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('✅ Posición actualizada en servidor:', data);
      
      // Actualizar estadísticas locales
      document.getElementById('puntos-actuales').textContent = data.puntos_totales;
      document.getElementById('distancia-actual').textContent = data.distancia_total_km.toFixed(2);
    } else {
      console.error('❌ Error al actualizar posición:', data.error);
    }
  })
  .catch(error => {
    console.error('❌ Error de red:', error);
  });
}

// ================================
// ACTUALIZAR UI LOCAL (OPCIONAL)
// ================================
function actualizarUILocal(distanciaMetros) {
  // Actualizar contador de distancia en la UI
  const distanciaKm = totalDistanciaMetros / 1000;
  const puntosGanados = Math.floor((totalDistanciaMetros / 5) * 10);
  
  // Actualizar elementos HTML (ajusta los IDs según tu HTML)
  const distanciaElement = document.getElementById('distancia-recorrida');
  const puntosElement = document.getElementById('puntos-ganados');
  
  if (distanciaElement) {
    distanciaElement.textContent = distanciaKm.toFixed(2) + ' km';
  }
  
  if (puntosElement) {
    puntosElement.textContent = puntosGanados + ' pts';
  }
}

// ================================
// DETENER EL RASTREO GPS
// ================================
function detenerRastreoGPS() {
  if (watchId !== null) {
    navigator.geolocation.clearWatch(watchId);
    console.log('⏹️ Rastreo GPS detenido');
    watchId = null;
    lastPosition = null;
  }
}

// ================================
// FUNCIÓN AUXILIAR: OBTENER CSRF TOKEN
// ================================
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

// ================================
// EJEMPLO DE USO EN TU HTML
// ================================
/*
<button id="btn-iniciar-caminata" onclick="iniciarCaminata()">
  🚶 Iniciar Caminata
</button>

<button id="btn-detener-caminata" onclick="detenerCaminata()" style="display:none;">
  ⏹️ Detener Caminata
</button>

<div id="stats-en-vivo">
  <p>Distancia: <span id="distancia-recorrida">0 km</span></p>
  <p>Puntos: <span id="puntos-ganados">0 pts</span></p>
</div>

<script>
function iniciarCaminata() {
  // 1. Crear la caminata en el backend primero
  fetch('/api/crear-caminata/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: JSON.stringify({
      titulo: 'Caminata del ' + new Date().toLocaleDateString(),
      localizacion: 'Popayán',
    })
  })
  .then(response => response.json())
  .then(data => {
    const walkId = data.walk_id;
    
    // 2. Iniciar el rastreo GPS
    iniciarRastreoGPS(walkId);
    
    // 3. Cambiar UI
    document.getElementById('btn-iniciar-caminata').style.display = 'none';
    document.getElementById('btn-detener-caminata').style.display = 'inline-block';
  });
}

function detenerCaminata() {
  // 1. Detener GPS
  detenerRastreoGPS();
  
  // 2. Marcar caminata como finalizada en backend
  fetch('/api/finalizar-caminata/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: JSON.stringify({
      walk_id: walkId
    })
  })
  .then(() => {
    alert('¡Caminata finalizada! 🎉');
    location.reload(); // Recargar para ver las nuevas estadísticas
  });
}
</script>
*/