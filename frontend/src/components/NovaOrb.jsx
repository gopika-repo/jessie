import { motion, AnimatePresence } from 'framer-motion';

export default function NovaOrb({ status = 'idle' }) {
  const getOrbState = () => {
    switch (status) {
      case 'listening':
        return {
          scale: 1.1,
          boxShadow: '0 0 80px rgba(6,182,212,0.8)',
          borderColor: 'rgba(6,182,212,0.9)',
          className: 'animate-pulse-fast bg-cyan-500/40 border-2'
        };
      case 'thinking':
        return {
          scale: 1.05,
          boxShadow: '0 0 60px rgba(139,92,246,0.6)',
          className: 'bg-purple-900/30'
        };
      case 'speaking':
        return {
          scale: 1,
          boxShadow: '0 0 70px rgba(16,185,129,0.5)',
          borderColor: 'rgba(16,185,129,0.7)',
          className: 'bg-green-500/30 border-2'
        };
      default: // idle
        return {
          scale: 1,
          boxShadow: '0 0 60px rgba(6,182,212,0.4)',
          borderColor: 'rgba(6,182,212,0.5)',
          className: 'animate-pulse bg-cyan-500/20 border-2'
        };
    }
  };

  const orbState = getOrbState();

  return (
    <div className="relative flex items-center justify-center w-[200px] h-[200px]">
      {/* Speaking Ripples */}
      <AnimatePresence>
        {status === 'speaking' && (
          <>
            <div className="absolute inset-0 rounded-full border border-green-400/50 animate-ripple" style={{ animationDelay: '0s' }} />
            <div className="absolute inset-0 rounded-full border border-green-400/50 animate-ripple" style={{ animationDelay: '0.5s' }} />
            <div className="absolute inset-0 rounded-full border border-green-400/50 animate-ripple" style={{ animationDelay: '1s' }} />
          </>
        )}
      </AnimatePresence>
      
      {/* Thinking rotating arc */}
      <AnimatePresence>
        {status === 'thinking' && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1, rotate: 360 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            className="absolute -inset-2 rounded-full border-[3px] border-transparent border-t-purple-500 border-r-purple-500"
          />
        )}
      </AnimatePresence>

      <motion.div
        animate={{
          scale: orbState.scale,
          boxShadow: orbState.boxShadow,
          borderColor: orbState.borderColor || 'transparent',
        }}
        transition={{ duration: 0.3 }}
        className={`absolute inset-0 rounded-full flex items-center justify-center ${orbState.className} z-10`}
      >
        {/* Inner Core */}
        <div className="w-[120px] h-[120px] bg-black/80 rounded-full flex items-center justify-center shadow-inner border border-white/5 backdrop-blur">
          <span className="font-['Orbitron'] text-cyan-400/80 tracking-[0.2em] text-sm">NOVA</span>
        </div>
      </motion.div>
    </div>
  );
}
