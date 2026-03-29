import React, { useState, useRef, useEffect } from 'react';
import { useNova } from './services/useNova';
import './index.css';

// Simple SVGs for Mic
const MicIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"></path>
      <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
      <line x1="12" y1="19" x2="12" y2="23"></line>
  </svg>
);
const SendIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="22" y1="2" x2="11" y2="13"></line>
      <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
  </svg>
);

export default function App() {
  const { status, messages, taskFeed, memoryFeed, isMicMuted, sendMessage, toggleMic } = useNova();
  const [inputText, setInputText] = useState('');
  const messagesEndRef = useRef(null);
  
  // Close / Drag Controls for Frameless Window
  const closeWindow = () => {
    if (window.api && window.api.nova) window.api.nova.close();
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, taskFeed]);

  const handleSend = (e) => {
    e.preventDefault();
    sendMessage(inputText);
    setInputText('');
  };

  // Determine Orb Animation State
  let orbClass = "nova-orb ";
  if (status === 'listening') orbClass += "orb-pulse";
  else if (status === 'thinking') orbClass += "orb-spin";
  else if (status === 'speaking') orbClass += "orb-wave";
  else orbClass += "orb-idle";

  return (
    <div className="h-screen w-full flex flex-col bg-opacity-70 bg-gradient-to-br from-[#0f172a] to-[#1e1e2f] text-gray-200 overflow-hidden font-sans border border-slate-700/50 rounded-lg shadow-2xl backdrop-blur-xl">
      
      {/* Top Bar - Draggable Area */}
      <div className="flex justify-between items-center p-3 drag-region bg-slate-900/40">
        <h1 className="text-sm font-semibold tracking-widest text-[#00e1ff]">NOVA</h1>
        <button onClick={closeWindow} className="no-drag text-gray-400 hover:text-red-500 transition-colors">
           <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 6L6 18M6 6l12 12"></path></svg>
        </button>
      </div>

      {/* Main Holographic Orb */}
      <div className="flex-none h-48 flex items-center justify-center relative">
         <div className={orbClass}>
           {/* Center Core */}
           <div className="w-16 h-16 rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 shadow-[0_0_30px_10px_rgba(0,225,255,0.4)] animate-pulse"></div>
           {/* Outer Ring */}
           <div className="absolute inset-0 m-auto w-24 h-24 rounded-full border border-cyan-500/30"></div>
         </div>
      </div>

      {/* Center Layout: split horizontally into Memory / Tasks -> Chat */}
      <div className="flex-1 flex flex-col px-4 gap-4 overflow-hidden">
         {/* Live Task Feed Panel */}
         <div className="h-28 overflow-y-auto w-full bg-slate-800/40 rounded border border-slate-700/50 p-2 text-xs space-y-1 font-mono">
            <h3 className="text-gray-400 font-bold mb-1 tracking-wider text-[10px] uppercase">Execution Trace</h3>
            {taskFeed.length === 0 && <span className="text-slate-500">Awaiting instructions...</span>}
            {taskFeed.map((task, i) => (
              <div key={i} className={`
                ${task.type === 'error' ? 'text-red-400' : ''}
                ${task.type === 'tool' ? 'text-cyan-400' : ''}
                ${task.type === 'result' ? 'text-green-400' : ''}
                ${task.type === 'thought' ? 'text-slate-300 italic' : ''}
              `}>
                ➤ {task.text}
              </div>
            ))}
         </div>

         {/* Chat Transcript Area */}
         <div className="flex-1 flex flex-col gap-3 overflow-y-auto no-scrollbar pb-2">
            {messages.map((msg, idx) => (
              <div key={idx} className={`w-full flex ${msg.role === 'nova' ? 'justify-start' : 'justify-end'}`}>
                 <div className={`
                    max-w-[85%] rounded-2xl px-4 py-2 text-sm leading-relaxed
                    ${msg.role === 'nova' ? 'bg-slate-800/80 rounded-tl-none border border-slate-700/50' : 'bg-cyan-600/90 text-white rounded-br-none'}
                 `}>
                    {msg.text || (msg.role === 'user' && !msg.isFinal ? "..." : "")}
                 </div>
              </div>
            ))}
            <div ref={messagesEndRef} />
         </div>
      </div>

      {/* Bottom Command Bar */}
      <div className="flex-none p-4 bg-slate-900/60 border-t border-slate-700/50 flex gap-2 items-center">
         <button 
           onClick={toggleMic} 
           className={`p-3 rounded-full transition-all duration-300 ${!isMicMuted ? 'bg-red-500/20 text-red-400 animate-pulse border border-red-500/50' : 'bg-slate-800 text-gray-400 border border-slate-700 hover:text-white hover:bg-slate-700'}`}
         >
            <MicIcon />
         </button>
         
         <form onSubmit={handleSend} className="flex-1 flex">
            <input 
              type="text" 
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Ask NOVA to launch an app, search the web, or read memory..."
              className="w-full bg-slate-800 border border-slate-700 rounded-full px-4 text-sm focus:outline-none focus:border-cyan-500/50 text-white placeholder-slate-500"
            />
         </form>
         
         <button 
           onClick={handleSend}
           disabled={!inputText.trim()}
           className="p-3 text-cyan-400 bg-cyan-900/20 rounded-full border border-cyan-800/30 hover:bg-cyan-800/40 disabled:opacity-50 transition-colors"
         >
            <SendIcon />
         </button>
      </div>

    </div>
  );
}
