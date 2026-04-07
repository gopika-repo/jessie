import { useState } from 'react';

export default function ChatBar({ status = 'idle', transcript = '', toggleMic, sendMessage }) {
  const [inputText, setInputText] = useState('');
  const isListening = status === 'listening';
  const isThinking = status === 'thinking';

  const handleSend = (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    if (sendMessage) sendMessage(inputText);
    setInputText('');
  };

  return (
    <div className="w-full bg-black/60 backdrop-blur border-t border-white/10 p-4 pb-6 flex flex-col gap-2 shadow-[0_-10px_40px_rgba(0,0,0,0.5)]">
      
      {/* Live Transcript Area */}
      <div className="h-6 px-12 text-center text-sm font-['Inter'] text-gray-400 italic flex items-center justify-center overflow-hidden">
        {transcript ? `"${transcript}"` : ''}
      </div>

      <div className="flex items-center gap-4 max-w-4xl mx-auto w-full">
        {/* Mic Button */}
        <button 
          onClick={toggleMic}
          className={`flex-none w-12 h-12 rounded-full flex items-center justify-center border-2 transition-all duration-300 ${isListening ? 'border-red-500 bg-red-500/20 text-red-400 animate-pulse' : 'border-cyan-500/50 bg-cyan-950/30 text-cyan-400 hover:bg-cyan-900/50'}`}
        >
          {isListening ? (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>
          ) : (
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/></svg>
          )}
        </button>

        {/* Input Field */}
        <form onSubmit={handleSend} className="flex-1">
          <input 
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            disabled={isThinking}
            placeholder={isThinking ? "NOVA is processing..." : "Ask NOVA anything..."}
            className="w-full bg-white/5 border border-white/10 rounded-full px-6 py-3 text-white placeholder:text-gray-500 focus:outline-none focus:border-cyan-500/50 focus:bg-white/10 transition-colors disabled:opacity-50"
          />
        </form>

        {/* Send Button */}
        <button 
          onClick={handleSend}
          disabled={!inputText.trim() || isThinking}
          className="flex-none w-12 h-12 rounded-full flex items-center justify-center bg-purple-600 hover:bg-purple-500 text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_20px_rgba(139,92,246,0.4)]"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
        </button>
      </div>
    </div>
  );
}
