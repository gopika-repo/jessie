import { useRef, useEffect, useCallback } from 'react';
import { useNovaStore } from '@store/novaStore';

/**
 * ParticleBackground — Full-screen canvas with floating particles
 * that react to the NOVA audio amplitude and state.
 */
export default function ParticleBackground() {
    const canvasRef = useRef(null);
    const particlesRef = useRef([]);
    const animFrameRef = useRef(null);

    const initParticles = useCallback((width, height) => {
        const particles = [];
        const count = 140;
        for (let i = 0; i < count; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,
                vx: (Math.random() - 0.5) * 0.3,
                vy: (Math.random() - 0.5) * 0.3,
                radius: Math.random() * 1.8 + 0.3,
                baseRadius: Math.random() * 1.8 + 0.3,
                opacity: Math.random() * 0.4 + 0.1,
                baseOpacity: Math.random() * 0.4 + 0.1,
                hue: Math.random() > 0.7 ? 270 : 187, // purple or cyan
            });
        }
        return particles;
    }, []);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        let width, height;

        const resize = () => {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
            particlesRef.current = initParticles(width, height);
        };

        resize();
        window.addEventListener('resize', resize);

        const draw = () => {
            const audioLevel = useNovaStore.getState().audioLevel;
            const novaState = useNovaStore.getState().novaState;

            ctx.clearRect(0, 0, width, height);

            // Subtle radial gradient overlay
            const grad = ctx.createRadialGradient(
                width * 0.5, height * 0.45, 0,
                width * 0.5, height * 0.45, width * 0.5
            );
            grad.addColorStop(0, 'rgba(6, 182, 212, 0.015)');
            grad.addColorStop(0.5, 'rgba(139, 92, 246, 0.008)');
            grad.addColorStop(1, 'transparent');
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, width, height);

            const speedMultiplier = novaState === 'listening' ? 2.5
                : novaState === 'thinking' ? 1.8
                : novaState === 'speaking' ? 1.5
                : 1;

            const sizeBoost = audioLevel * 3;

            for (const p of particlesRef.current) {
                // Update position
                p.x += p.vx * speedMultiplier;
                p.y += p.vy * speedMultiplier;

                // Wrap around edges
                if (p.x < 0) p.x = width;
                if (p.x > width) p.x = 0;
                if (p.y < 0) p.y = height;
                if (p.y > height) p.y = 0;

                // Audio-reactive size and opacity
                p.radius = p.baseRadius + sizeBoost;
                p.opacity = p.baseOpacity + audioLevel * 0.3;

                // Draw particle
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                const hue = p.hue;
                const sat = hue === 187 ? '80%' : '70%';
                const light = hue === 187 ? '47%' : '66%';
                ctx.fillStyle = `hsla(${hue}, ${sat}, ${light}, ${p.opacity})`;
                ctx.fill();
            }

            // Draw connection lines between nearby particles
            for (let i = 0; i < particlesRef.current.length; i++) {
                for (let j = i + 1; j < particlesRef.current.length; j++) {
                    const a = particlesRef.current[i];
                    const b = particlesRef.current[j];
                    const dx = a.x - b.x;
                    const dy = a.y - b.y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    const maxDist = 100 + audioLevel * 60;

                    if (dist < maxDist) {
                        const alpha = (1 - dist / maxDist) * 0.08;
                        ctx.beginPath();
                        ctx.moveTo(a.x, a.y);
                        ctx.lineTo(b.x, b.y);
                        ctx.strokeStyle = `rgba(6, 182, 212, ${alpha})`;
                        ctx.lineWidth = 0.5;
                        ctx.stroke();
                    }
                }
            }

            animFrameRef.current = requestAnimationFrame(draw);
        };

        draw();

        return () => {
            window.removeEventListener('resize', resize);
            cancelAnimationFrame(animFrameRef.current);
        };
    }, [initParticles]);

    return <canvas ref={canvasRef} className="particle-canvas" />;
}
