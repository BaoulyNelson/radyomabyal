/**
 * RadyoMabyalFM - Player JavaScript
 * Handles audio player functionality and mini player
 */

document.addEventListener('DOMContentLoaded', function() {
    // Mini player functionality
    const miniPlayer = document.getElementById('mini-player');
    const miniPlayBtn = document.getElementById('mini-play-btn');
    const miniCloseBtn = document.getElementById('mini-close-btn');
    
    // Initialize mini player if it exists
    if (miniPlayer && miniPlayBtn && miniCloseBtn) {
        let miniAudio = null;
        
        // Show mini player
        function showMiniPlayer() {
            miniPlayer.classList.remove('d-none');
        }
        
        // Hide mini player
        function hideMiniPlayer() {
            miniPlayer.classList.add('d-none');
            if (miniAudio) {
                miniAudio.pause();
                miniAudio = null;
            }
        }
        
        // Toggle play/pause
        miniPlayBtn.addEventListener('click', function() {
            if (!miniAudio) {
                // Get stream URL from data attribute or settings
                const streamUrl = miniPlayer.dataset.streamUrl || '';
                if (streamUrl) {
                    miniAudio = new Audio(streamUrl);
                    miniAudio.play();
                    miniPlayBtn.innerHTML = '<i class="bi bi-pause-fill"></i>';
                }
            } else {
                if (miniAudio.paused) {
                    miniAudio.play();
                    miniPlayBtn.innerHTML = '<i class="bi bi-pause-fill"></i>';
                } else {
                    miniAudio.pause();
                    miniPlayBtn.innerHTML = '<i class="bi bi-play-fill"></i>';
                }
            }
        });
        
        // Close mini player
        miniCloseBtn.addEventListener('click', function() {
            hideMiniPlayer();
        });
    }
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add fade-in animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe all cards
    document.querySelectorAll('.card').forEach(card => {
        observer.observe(card);
    });
    
    // Bootstrap tooltip initialization
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Audio player enhancements
    const audioPlayers = document.querySelectorAll('audio');
    audioPlayers.forEach(audio => {
        // Add loading indicator
        audio.addEventListener('loadstart', function() {
            console.log('Loading audio...');
        });
        
        // Handle errors
        audio.addEventListener('error', function() {
            console.error('Error loading audio');
            const errorMsg = document.createElement('div');
            errorMsg.className = 'alert alert-danger mt-2';
            errorMsg.textContent = 'Erreur lors du chargement de l\'audio. Veuillez réessayer.';
            audio.parentNode.appendChild(errorMsg);
        });
        
        // Log when audio is ready
        audio.addEventListener('canplay', function() {
            console.log('Audio ready to play');
        });
    });
    
    // Form validation enhancement
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
    
    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Lazy loading for images
    if ('loading' in HTMLImageElement.prototype) {
        const images = document.querySelectorAll('img[loading="lazy"]');
        images.forEach(img => {
            img.src = img.dataset.src || img.src;
        });
    } else {
        // Fallback for browsers that don't support lazy loading
        const script = document.createElement('script');
        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/lazysizes/5.3.2/lazysizes.min.js';
        document.body.appendChild(script);
    }
    
    // Track audio play events (for analytics)
    document.querySelectorAll('audio').forEach(audio => {
        audio.addEventListener('play', function() {
            console.log('Audio playback started:', audio.src);
            // Add your analytics tracking here
        });
    });
    
    // Keyboard navigation enhancement
    document.addEventListener('keydown', function(e) {
        // Escape key closes modals and mini player
        if (e.key === 'Escape') {
            if (miniPlayer && !miniPlayer.classList.contains('d-none')) {
                hideMiniPlayer();
            }
        }
    });
    
    // Add active class to current nav item based on URL
    const currentLocation = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentLocation) {
            link.classList.add('active');
        }
    });
    
    // Performance: Preload audio on hover for better UX
    const playButtons = document.querySelectorAll('a[href*="live"], a[href*="episode"]');
    playButtons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            // Preconnect to audio sources
            const link = document.createElement('link');
            link.rel = 'preconnect';
            link.href = this.href;
            document.head.appendChild(link);
        }, { once: true });
    });
});

// Utility function to format duration
function formatDuration(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    
    if (hours > 0) {
        return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
}

// Export for use in other scripts
window.RadyoPlayer = {
    formatDuration: formatDuration
};