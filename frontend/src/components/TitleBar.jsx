import React from 'react';

export default function TitleBar() {
  const minimize = () => {
    if (window.electron?.window?.minimize) window.electron.window.minimize();
  };

  const maximize = () => {
    if (window.electron?.window?.maximize) window.electron.window.maximize();
  };

  const close = () => {
    if (window.electron?.window?.close) window.electron.window.close();
  };

  return (
    <div 
      className="fixed top-0 w-full h-[32px] bg-black/80 backdrop-blur border-b border-white/5 flex items-center justify-between z-[9999]"
      style={{ WebkitAppRegion: 'drag' }}
    >
      <div className="flex items-center gap-3 px-4">
        <span className="w-4 h-4 rounded-full bg-cyan-500/80 shadow-[0_0_10px_rgba(6,182,212,0.8)]" />
        <span className="text-cyan-400 font-['Orbitron'] text-xs font-bold tracking-[0.2em]">NOVA</span>
      </div>

      <div className="flex h-full" style={{ WebkitAppRegion: 'no-drag' }}>
        <button onClick={minimize} className="px-4 text-gray-400 hover:bg-white/10 hover:text-white transition-colors flex items-center justify-center">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="5" y1="12" x2="19" y2="12"/></svg>
        </button>
        <button onClick={maximize} className="px-4 text-gray-400 hover:bg-white/10 hover:text-white transition-colors flex items-center justify-center">
          <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/></svg>
        </button>
        <button onClick={close} className="px-4 text-gray-400 hover:bg-red-500 hover:text-white transition-colors flex items-center justify-center">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>
    </div>
  );
}
