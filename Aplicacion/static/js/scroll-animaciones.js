// ========== ANIMACIONES DE SCROLL OPTIMIZADAS ==========

// Configuración del Intersection Observer para animaciones
var observerOptions = {
    root: null,
    rootMargin: '0px',
    threshold: 0.1
};

// Callback para cuando los elementos entran en el viewport
var observerCallback = function(entries, observer) {
    entries.forEach(function(entry) {
        if (entry.isIntersecting) {
            entry.target.classList.add('animated');
            // Una vez animado, dejar de observar (mejor rendimiento)
            observer.unobserve(entry.target);
        }
    });
};

// Crear el observer
var scrollObserver = new IntersectionObserver(observerCallback, observerOptions);

// Función para inicializar las animaciones
function initScrollAnimations() {
    var animatedElements = document.querySelectorAll('.animate-on-scroll');
    
    animatedElements.forEach(function(element) {
        scrollObserver.observe(element);
    });
}

// Inicializar cuando el DOM esté listo
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initScrollAnimations);
} else {
    initScrollAnimations();
}

// ========== SMOOTH SCROLL PARA ANCLAS ==========
document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
    anchor.addEventListener('click', function (e) {
        var href = this.getAttribute('href');
        
        // Evitar procesar # vacío
        if (href === '#' || href === '#!') {
            return;
        }
        
        e.preventDefault();
        var target = document.querySelector(href);
        
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// ========== OPTIMIZACIÓN: PAUSAR CARRUSEL CUANDO NO ESTÁ VISIBLE ==========
document.addEventListener('visibilitychange', function() {
    if (typeof bootstrap !== 'undefined') {
        var carousels = document.querySelectorAll('.carousel');
        carousels.forEach(function(carousel) {
            var bsCarousel = bootstrap.Carousel.getInstance(carousel);
            if (bsCarousel) {
                if (document.hidden) {
                    bsCarousel.pause();
                } else {
                    bsCarousel.cycle();
                }
            }
        });
    }
});

// ========== TOOLTIPS BOOTSTRAP ==========
if (typeof bootstrap !== 'undefined') {
    var tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(function(tooltipTriggerEl) {
        new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

console.log('✅ Script de animaciones cargado correctamente');