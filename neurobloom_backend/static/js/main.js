// NeuroBloom - Main JavaScript
console.log('NeuroBloom Mental Wellness Platform Loaded');

// Smooth scroll for navigation links
document.addEventListener('DOMContentLoaded', function() {
    // Add any global JavaScript functionality here
    
    // Smooth transitions
    document.body.classList.add('loaded');
    
    // Add click handlers for navigation
    const navLinks = document.querySelectorAll('a[href^="#"]');
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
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
});