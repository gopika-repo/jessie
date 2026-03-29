import { useRef, useEffect } from 'react';
import { useNovaStore } from '@store/novaStore';

/**
 * WaveformRing — Canvas-based circular audio visualizer rendered around the orb.
 * Draws animated frequency bars in a circular pattern using simulated audio data.
 */
export default function WaveformRing() {
    const canvasRef = useRef(null);
    const animRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const size = 320;
        const dpr = window.devicePixelRatio || 1;
        canvas.width = size * dpr;
        canvas.height = size * dpr;
        canvas.style.width = `${size}px`;
        canvas.style.height = `${size}px`;
        ctx.scale(dpr, dpr);

        const cx = size / 2;
        const cy = size / 2;
        const barCount = 64;
        const innerRadius = 108;
        const maxBarLen = 40;

        // Simulated frequency bins (smoothed random)
        const bins = new Float32Array(barCount);
        const targetBins = new Float32Array(barCount);

        const draw = () => {
            const audioLevel = useNovaStore.getState().audioLevel;
            const novaState = useNovaStore.getState().novaState;

            ctx.clearRect(0, 0, size, size);

            // Generate target bins based on state
            const intensity = novaState === 'idle' ? 0.15
                : novaState === 'listening' ? 0.6 + audioLevel * 0.4
                : novaState === 'thinking' ? 0.4
                : novaState === 'speaking' ? 0.5 + audioLevel * 0.3
                : 0.15;

            for (let i = 0; i < barCount; i++) {
                const wave = Math.sin(Date.now() / (600 - intensity * 300) + i * 0.4) * 0.5 + 0.5;
                const noise = Math.random() * 0.3;
                targetBins[i] = (wave * 0.7 + noise * 0.3) * intensity;
            }

            // Smooth interpolation
            for (let i = 0; i < barCount; i++) {
                bins[i] += (targetBins[i] - bins[i]) * 0.12;
            }

            // Color based on state
            let hue1, hue2;
            switch (novaState) {
                case 'listening': hue1 = '187, 80%, 47%'; hue2 = '187, 80%, 47%'; break;
                case 'thinking': hue1 = '38, 92%, 50%'; hue2 = '270, 80%, 66%'; break;
                case 'speaking': hue1 = '160, 84%, 39%'; hue2 = '187, 80%, 47%'; break;
                default: hue1 = '187, 80%, 47%'; hue2 = '270, 80%, 66%'; break;
            }

            for (let i = 0; i < barCount; i++) {
                const angle = (i / barCount) * Math.PI * 2 - Math.PI / 2;
                const barLen = bins[i] * maxBarLen + 2;
                const x1 = cx + Math.cos(angle) * innerRadius;
                const y1 = cy + Math.sin(angle) * innerRadius;
                const x2 = cx + Math.cos(angle) * (innerRadius + barLen);
                const y2 = cy + Math.sin(angle) * (innerRadius + barLen);

                const alpha = 0.3 + bins[i] * 0.7;
                const t = i / barCount;
                const hue = t < 0.5 ? hue1 : hue2;

                ctx.beginPath();
                ctx.moveTo(x1, y1);
                ctx.lineTo(x2, y2);
                ctx.strokeStyle = `hsla(${hue}, ${alpha})`;
                ctx.lineWidth = 2.5;
                ctx.lineCap = 'round';
                ctx.stroke();
            }

            // Inner glow circle
            const glowAlpha = 0.03 + intensity * 0.05;
            const gradient = ctx.createRadialGradient(cx, cy, innerRadius * 0.6, cx, cy, innerRadius);
            gradient.addColorStop(0, `rgba(6, 182, 212, ${glowAlpha})`);
            gradient.addColorStop(1, 'transparent');
            ctx.fillStyle = gradient;
            ctx.fillRect(0, 0, size, size);

            animRef.current = requestAnimationFrame(draw);
        };

        draw();

        return () => cancelAnimationFrame(animRef.current);
    }, []);

    return <canvas ref={canvasRef} className="waveform-ring-canvas" />;
}
