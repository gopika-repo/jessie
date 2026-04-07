import { motion, AnimatePresence } from 'framer-motion';
import { useEffect, useRef } from 'react';

export default function ChatHistory({ messages = [] }) {
  const containerRef = useRef(null);
  
  useEffect(() => {
    if (containerRef.current) {
        containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages]);

  const recent = messages.slice(-5);

  return (
    <div 
      className="absolute left-1/2 -translate-x-1/2 bottom-28 w-full max-w-2xl h-[280px] pointer-events-none z-10 flex flex-col justify-end pb-4 overflow-hidden" 
      style={{ maskImage: 'linear-gradient(to bottom, transparent, black 20%, black 100%)', WebkitMaskImage: 'linear-gradient(to bottom, transparent, black 20%, black 100%)' }}
    >
      <div ref={containerRef} className="flex flex-col gap-3 px-8 overflow-y-auto no-scrollbar pointer-events-auto max-h-full">
        <AnimatePresence>
          {recent.map((msg, i) => (
            <motion.div
              key={msg.timestamp + '_' + i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className={`max-w-[80%] rounded-2xl px-5 py-3 shadow-lg backdrop-blur-md ${
                msg.role === 'user' 
                  ? 'bg-cyan-600/80 text-white self-end ml-auto rounded-tr-sm border border-cyan-400/50' 
                  : 'bg-slate-800/90 border border-cyan-500/30 text-cyan-50 self-start mr-auto rounded-tl-sm'
              }`}
            >
              <div className="text-[10px] opacity-50 mb-1 font-mono tracking-widest">{msg.role === 'user' ? 'YOU' : 'NOVA'}</div>
              <div className="text-sm leading-relaxed whitespace-pre-wrap">{msg.text}</div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
