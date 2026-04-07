import { useRef, useEffect } from 'react';

export default function WaveformRing({ isActive, audioStream }) {
  const canvasRef = useRef(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let animationFrameId;
    let dataArray = new Uint8Array(64).fill(0);

    const draw = () => {
      // Simulate audio data if active but no real stream attached for demo purposes
      if (isActive && !audioStream) {
        for (let i = 0; i < dataArray.length; i++) {
          dataArray[i] = Math.random() * 255;
        }
      } else if (!isActive) {
        dataArray.fill(0);
      }

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const radius = 130; // Within the 300px canvas size (150px center)
      
      if (!isActive) {
        // Flat circle
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
        ctx.strokeStyle = 'rgba(6,182,212,0.2)';
        ctx.lineWidth = 2;
        ctx.stroke();
      } else {
        // Frequency bars
        const bars = 64;
        const angleStep = (Math.PI * 2) / bars;
        ctx.beginPath();
        
        for (let i = 0; i < bars; i++) {
          const value = dataArray[i];
          const barHeight = (value / 255) * 30; // Max height 30px
          const angle = i * angleStep;
          
          const x1 = centerX + Math.cos(angle) * radius;
          const y1 = centerY + Math.sin(angle) * radius;
          const x2 = centerX + Math.cos(angle) * (radius + barHeight);
          const y2 = centerY + Math.sin(angle) * (radius + barHeight);
          
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
        }
        
        ctx.strokeStyle = 'rgba(6,182,212,0.8)';
        ctx.lineWidth = 3;
        ctx.lineCap = 'round';
        ctx.stroke();
      }

      animationFrameId = requestAnimationFrame(draw);
    };
    
    draw();
    
    return () => cancelAnimationFrame(animationFrameId);
  }, [isActive, audioStream]);

  return (
    <canvas 
      ref={canvasRef} 
      width={300} 
      height={300} 
      className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 pointer-events-none z-0" 
    />
  );
}
