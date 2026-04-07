export default function MemoryPanel({ memories = [] }) {
  return (
    <div className="h-full w-full bg-black/40 backdrop-blur border-r border-cyan-500/20 flex flex-col p-4 shadow-2xl overflow-hidden">
      <div className="mb-4">
        <h2 className="text-cyan-400 text-xs uppercase tracking-[0.2em] font-bold opacity-80">Memory</h2>
      </div>
      
      <div className="flex-1 overflow-y-auto no-scrollbar pr-2 space-y-3">
        {memories.length === 0 ? (
          <div className="text-gray-500 text-sm font-mono italic text-center mt-10">
            No memories yet
          </div>
        ) : (
          memories.map((mem, i) => (
            <div key={i} className="bg-cyan-950/30 border border-cyan-500/10 rounded-lg p-3 shadow-md hover:border-cyan-500/30 transition-colors">
               <div className="flex items-center gap-2 mb-2">
                 <span className="bg-purple-500/20 text-purple-300 text-[10px] uppercase font-bold px-2 py-0.5 rounded-full border border-purple-500/30">
                   {mem.category || 'General'}
                 </span>
                 <span className="text-[10px] text-gray-500 ml-auto">{mem.timestamp || 'Just now'}</span>
               </div>
               <div className="text-white font-medium text-sm mb-1 leading-tight">{mem.key}</div>
               <div className="text-cyan-400/70 text-xs font-mono break-words">{mem.value}</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
