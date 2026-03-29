import { useRef, useEffect } from 'react';
import './Waveform.css';

/**
 * Waveform — Animated audio waveform visualizer.
 * Renders a canvas-based waveform that reacts to the listening state.
 */
export default function Waveform({ isListening }) {
    const canvasRef = useRef(null);
    const animationRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const width = canvas.width = canvas.offsetWidth * 2;
        const height = canvas.height = canvas.offsetHeight * 2;
        ctx.scale(2, 2);

        const drawWidth = width / 2;
        const drawHeight = height / 2;
        const bars = 48;
        const barWidth = drawWidth / bars - 2;

        function draw() {
            ctx.clearRect(0, 0, drawWidth, drawHeight);

            for (let i = 0; i < bars; i++) {
                const amplitude = isListening
                    ? Math.random() * drawHeight * 0.6 + drawHeight * 0.1
                    : Math.sin(Date.now() / 800 + i * 0.3) * 8 + 10;

                const x = i * (barWidth + 2);
                const y = (drawHeight - amplitude) / 2;

                const gradient = ctx.createLinearGradient(x, y, x, y + amplitude);
                gradient.addColorStop(0, 'rgba(0, 229, 255, 0.8)');
                gradient.addColorStop(1, 'rgba(124, 77, 255, 0.4)');

                ctx.fillStyle = gradient;
                ctx.beginPath();
                ctx.roundRect(x, y, barWidth, amplitude, 2);
                ctx.fill();
            }

            animationRef.current = requestAnimationFrame(draw);
        }

        draw();
        return () => cancelAnimationFrame(animationRef.current);
    }, [isListening]);

    return (
        <div className="nova-panel waveform" id="waveform-panel">
            <h3 className="waveform__title">
                {isListening ? '🎙️ Listening…' : '◆ NOVA'}
            </h3>
            <canvas ref={canvasRef} className="waveform__canvas" />
        </div>
    );
}
