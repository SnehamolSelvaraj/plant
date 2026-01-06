// Main JavaScript file for the Plant Disease Prediction project

// Check if jQuery is loaded
if (typeof jQuery !== 'undefined') {
    // Initialize counterUp plugin if it exists
    if (jQuery.fn.counterUp) {
        jQuery(window).on('load', function() {
            jQuery('.counter').counterUp({
                delay: 10,
                time: 1000
            });
        });
    } else {
        // Fallback if counterUp is not available
        console.warn('counterUp plugin not found. Counters will not animate.');
    }
} else {
    console.error('jQuery is not loaded. Some functionality may not work.');
}

// Smooth scrolling for anchor links
jQuery(document).ready(function($) {
    // Smooth scrolling for navigation links
    $('a[href^="#"]').on('click', function(event) {
        var target = $($(this).attr('href'));
        if (target.length) {
            event.preventDefault();
            $('html, body').animate({
                scrollTop: target.offset().top - 70
            }, 1000);
        }
    });
    
    // Mobile menu toggle
    $('.mobile-menu-toggle').on('click', function() {
        $('.mobile-menu').slideToggle();
    });
    
    // Form validation
    $('form').on('submit', function() {
        $(this).find('input[required]').each(function() {
            if ($(this).val() === '') {
                $(this).addClass('error');
            } else {
                $(this).removeClass('error');
            }
        });
    });
    
    // Handle image uploads for plant disease prediction
    if ($('#predictionForm').length > 0) {
        $('#predictionForm').on('submit', function(e) {
            // Show loading indicator when form is submitted
            $('#loadingIndicator').show();
        });
    }
});

// WOW.js initialization for animations
if (typeof WOW !== 'undefined') {
    new WOW().init();
}

// Owl Carousel initialization if available
if (typeof jQuery.fn.owlCarousel !== 'undefined') {
    jQuery(document).ready(function($) {
        $('.owl-carousel').owlCarousel({
            loop: true,
            margin: 10,
            nav: true,
            responsive: {
                0: {
                    items: 1
                },
                600: {
                    items: 3
                },
                1000: {
                    items: 4
                }
            }
        });
    });
}