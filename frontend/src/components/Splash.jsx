import React, { useState, useEffect } from 'react';

const steps = [
  "Starting core services...",
  "Loading LLM...",
  "Initializing voice pipeline...",
  "NOVA is ready"
];

export default function Splash() {
  const [stepIndex, setStepIndex] = useState(0);

  useEffect(() => {
    // Fake progress sequence
    const interval = setInterval(() => {
      setStepIndex(prev => {
        if (prev < steps.length - 1) return prev + 1;
        clearInterval(interval);
        return prev;
      });
    }, 1500);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="fixed inset-0 bg-[#030712] z-[10000] flex flex-col items-center justify-center pointer-events-auto">
      <div className="w-[120px] h-[120px] bg-black/80 rounded-full flex items-center justify-center shadow-[0_0_100px_rgba(6,182,212,0.4)] border-2 border-cyan-400 animate-pulse mb-12">
        <span className="font-['Orbitron'] text-cyan-400 tracking-[0.2em] text-xl font-bold">NOVA</span>
      </div>

      <div className="w-64 h-1 bg-white/10 rounded-full overflow-hidden mb-4 relative">
        <div 
          className="absolute left-0 top-0 h-full bg-cyan-400 transition-all duration-1000 ease-out shadow-[0_0_10px_rgba(6,182,212,0.8)]"
          style={{ width: `${((stepIndex + 1) / steps.length) * 100}%` }}
        />
      </div>

      <div className="text-cyan-500/80 font-mono text-xs tracking-widest uppercase animate-pulse">
        {steps[stepIndex]}
      </div>
    </div>
  );
}
