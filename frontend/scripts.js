document.addEventListener('DOMContentLoaded', function () {
    // Set current year in footer
    document.getElementById('currentYear').textContent = new Date().getFullYear();

    // Initialize components
    initNetworkBackground();
    initTypewriter();
    // initSearchForm();
});

// Network Background
function initNetworkBackground() {
    const canvas = document.getElementById('networkCanvas');
    const ctx = canvas.getContext('2d');
    let particles = [];
    let expansionPoints = [];
    let mousePosition = { x: -1000, y: -1000 };

    // Set canvas size
    function handleResize() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        initializeParticles();
    }

    window.addEventListener('resize', handleResize);
    handleResize();

    // Mouse tracking
    function trackMouse(e) {
        mousePosition = { x: e.clientX, y: e.clientY };
        // Create expansion point at mouse position
        expansionPoints.push({
            x: e.clientX,
            y: e.clientY,
            life: 100 // Initial life
        });
    }

    function trackTouch(e) {
        if (e.touches.length > 0) {
            mousePosition = { x: e.touches[0].clientX, y: e.touches[0].clientY };
            // Create expansion point at touch position
            expansionPoints.push({
                x: e.touches[0].clientX,
                y: e.touches[0].clientY,
                life: 100 // Initial life
            });
        }
    }

    window.addEventListener('mousemove', trackMouse);
    window.addEventListener('touchmove', trackTouch);
    window.addEventListener('click', trackMouse);
    window.addEventListener('touchstart', trackTouch);

    // Create particles
    function initializeParticles() {
        particles = [];
        const particleCount = Math.min(Math.floor(window.innerWidth * window.innerHeight / 10000), 150);

        const colors = [
            '#FF4B8A', // Pink
            '#4CC4FF', // Blue
            '#22E6B9', // Teal
            '#FFD166', // Yellow
            '#9B4DFF', // Purple
        ];

        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                vx: (Math.random() - 0.5) * 0.5,
                vy: (Math.random() - 0.5) * 0.5,
                radius: Math.random() * 2 + 1,
                color: colors[Math.floor(Math.random() * colors.length)]
            });
        }
    }

    // Animation loop
    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Update expansion points
        for (let i = expansionPoints.length - 1; i >= 0; i--) {
            expansionPoints[i].life -= 1;
            if (expansionPoints[i].life <= 0) {
                expansionPoints.splice(i, 1);
            }
        }

        // Update and draw particles
        particles.forEach(particle => {
            // Basic movement
            particle.x += particle.vx;
            particle.y += particle.vy;

            // Boundary check
            if (particle.x < 0 || particle.x > canvas.width) particle.vx *= -1;
            if (particle.y < 0 || particle.y > canvas.height) particle.vy *= -1;

            // Apply force from expansion points
            expansionPoints.forEach(point => {
                const dx = particle.x - point.x;
                const dy = particle.y - point.y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                const force = (point.life / 100) * 15 / (distance + 1);

                if (distance < 200) {
                    particle.vx += dx / distance * force;
                    particle.vy += dy / distance * force;
                }
            });

            // Apply force from mouse
            const dx = particle.x - mousePosition.x;
            const dy = particle.y - mousePosition.y;
            const distance = Math.sqrt(dx * dx + dy * dy);

            if (distance < 200) {
                const force = 10 / (distance + 1);
                particle.vx += dx / distance * force;
                particle.vy += dy / distance * force;
            }

            // Speed limit
            const speed = Math.sqrt(particle.vx * particle.vx + particle.vy * particle.vy);
            if (speed > 2) {
                particle.vx = (particle.vx / speed) * 2;
                particle.vy = (particle.vy / speed) * 2;
            }

            // Draw particle
            ctx.beginPath();
            ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            ctx.fillStyle = particle.color;
            ctx.fill();
        });

        // Draw connections
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
        ctx.lineWidth = 0.5;

        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < 100) {
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(255, 255, 255, ${(1 - distance / 100) * 0.2})`;
                    ctx.stroke();
                }
            }
        }

        requestAnimationFrame(animate);
    }

    animate();
}

// Typewriter effect
function initTypewriter() {
    const typewriterElement = document.getElementById('typewriterText');
    const text = "Find the best price";
    let currentText = '';
    let isTyping = true;
    let currentIndex = 0;
    const typingSpeed = 150;
    const erasingSpeed = 100;
    const delayBeforeErasing = 2000;
    const delayBeforeTyping = 500;

    function typewriterEffect() {
        if (isTyping) {
            if (currentIndex < text.length) {
                currentText += text.charAt(currentIndex);
                typewriterElement.textContent = currentText;
                currentIndex++;
                setTimeout(typewriterEffect, typingSpeed);
            } else {
                setTimeout(() => {
                    isTyping = false;
                    typewriterEffect();
                }, delayBeforeErasing);
            }
        } else {
            if (currentText.length === 0) {
                isTyping = true;
                currentIndex = 0;
                setTimeout(typewriterEffect, delayBeforeTyping);
            } else {
                currentText = currentText.slice(0, -1);
                typewriterElement.textContent = currentText;
                setTimeout(typewriterEffect, erasingSpeed);
            }
        }
    }

    typewriterEffect();
}

async function compareProduct() {
    const query = document.getElementById("queryInput").value.trim();
    const resultDiv = document.getElementById("results");
    const summaryDiv = document.getElementById("summary");

    if (!query) {
        resultDiv.innerHTML = "<p>Please enter a product name.</p>";
        summaryDiv.innerHTML = "";
        return;
    }

    resultDiv.innerHTML = "<p>Loading...</p>";
    summaryDiv.innerHTML = "";

    try {
        const response = await fetch(`https://ayush959880.pythonanywhere.com/compare?query=${encodeURIComponent(query)}`);
        // const response = await fetch(`http://127.0.0.1:8000/compare?query=${encodeURIComponent(query)}`);
        const data = await response.json();
        console.log(data);

        resultDiv.innerHTML = "";

        for (const [site, details] of Object.entries(data)) {
            const card = document.createElement("div");
            card.className = "product-card";

            card.innerHTML = `
                <img src="${details.image}" alt="${details.title}" class="product-image" />
                <div class="product-info">
                    <h2 class="product-title">${details.title}</h2>
                    <p class="product-site">${site.toUpperCase()}</p>
                    <p class="product-price">${details.price}</p>
                    <p class="product-rating">${details.rating}</p>
                    <p class="product-availability"><strong>Available:</strong> ${details.available ? "Yes ✅" : "No ❌"}</p>
                    ${details.note ? `<p class="product-note">💡 ${details.note}</p>` : ""}
                    <a href="${details.url}" target="_blank" class="visit-btn">Visit Product 🔗</a>
                </div>
            `;

            resultDiv.appendChild(card);
        }

    } catch (err) {
        resultDiv.innerHTML = "<p>Error fetching data. Please try again later.</p>";
        summaryDiv.innerHTML = "";
        console.error(err);
    }
}

