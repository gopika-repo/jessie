import { motion, AnimatePresence } from 'framer-motion';

export default function TaskFeedPanel({ steps = [] }) {
  const getRenderStyle = (type) => {
    switch (type) {
      case 'thinking':
        return {
          borderClass: 'border-l-amber-500',
          icon: '🧠',
          textClass: 'text-gray-400 italic',
        };
      case 'tool_call':
        return {
          borderClass: 'border-l-purple-500',
          icon: '⚙️',
          textClass: 'text-purple-300 font-mono',
        };
      case 'tool_result':
        return {
          borderClass: 'border-l-green-500',
          icon: '✅',
          textClass: 'text-green-300/80 text-xs font-mono',
        };
      case 'response':
        return {
          borderClass: 'border-l-cyan-500',
          icon: '💬',
          textClass: 'text-white',
        };
      default:
        return {
          borderClass: 'border-l-gray-500',
          icon: '•',
          textClass: 'text-gray-300',
        };
    }
  };

  return (
    <div className="h-full w-full bg-black/40 backdrop-blur border-l border-purple-500/20 flex flex-col p-4 shadow-2xl overflow-hidden">
      <div className="mb-4">
        <h2 className="text-purple-400 text-xs uppercase tracking-[0.2em] font-bold opacity-80">Execution Trace</h2>
      </div>

      <div className="flex-1 overflow-y-auto no-scrollbar pr-2 flex flex-col justify-end">
        <div className="space-y-3 flex flex-col justify-end min-h-full">
          <AnimatePresence>
            {steps.length === 0 ? (
              <div className="text-gray-500 text-sm font-mono italic text-center mt-auto mb-10 w-full">
                Awaiting instructions...
              </div>
            ) : (
              steps.map((step, i) => {
                const style = getRenderStyle(step.type);
                return (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className={`bg-slate-900/50 border border-slate-700/50 border-l-4 rounded-r-lg p-3 shadow-md ${style.borderClass}`}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs">{style.icon}</span>
                      <span className="text-[10px] text-gray-500 ml-auto">{step.timestamp || 'Just now'}</span>
                    </div>
                    <div className={`text-sm leading-tight break-words ${style.textClass}`}>
                      {step.content}
                    </div>
                  </motion.div>
                );
              })
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
