import React, { useState, useEffect } from 'react';
import NovaOrb from './components/NovaOrb';
import WaveformRing from './components/WaveformRing';
import MemoryPanel from './components/MemoryPanel';
import TaskFeedPanel from './components/TaskFeedPanel';
import ChatBar from './components/ChatBar';
import ParticleBackground from './components/ParticleBackground';
import TopBar from './components/TopBar';
import TitleBar from './components/TitleBar';
import Splash from './components/Splash';
import ChatHistory from './components/ChatHistory';
import { useNova } from './hooks/useNova';

export default function App() {
  const { 
    status, 
    taskFeed, 
    memoryFeed, 
    chatHistory, 
    liveTranscript, 
    isConnected, 
    sendMessage, 
    toggleMic, 
    clearTaskFeed,
    toasts
  } = useNova();

  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    // Dismiss splash if connected
    if (isConnected) {
      setShowSplash(false);
      return;
    }
    // 5-second fallback timeout
    const timeout = setTimeout(() => {
        setShowSplash(false);
    }, 5000);
    return () => clearTimeout(timeout);
  }, [isConnected]);

  // Assuming audioLevel isn't fully implemented in WS yet, let's derive a mock one if needed, 
  // or just use 0. The ParticleBackground expects an audioAmplitude prop.
  // We can pass a simulated audioLevel based on 'speaking' or 'listening' state
  const mockAudioLevel = status === 'listening' ? 0.4 : status === 'speaking' ? 0.3 : 0;

  return (
    <div className="relative w-screen h-screen bg-[#030712] overflow-hidden font-['Inter'] flex flex-col pt-[32px] rounded-lg border border-white/10 shadow-2xl">
      <TitleBar />
      {showSplash && <Splash />}
      
      {/* Top Bar */}
      <TopBar status={status} isConnected={isConnected} />

      {/* Toast Notification Container */}
      <div className="absolute top-16 right-4 z-50 flex flex-col gap-2 pointer-events-none">
        {toasts.map(toast => (
          <div 
            key={toast.id} 
            className={`pointer-events-auto px-4 py-3 rounded-lg shadow-xl border flex items-center gap-2 transition-all duration-300 animate-[pulse_0.2s_ease-out]
              ${toast.type === 'error' ? 'bg-red-950/80 border-red-500/50 text-red-200' : 'bg-green-950/80 border-green-500/50 text-green-200'}`}
          >
            <span className="text-sm font-medium">{toast.message}</span>
          </div>
        ))}
      </div>

      <div className="flex-1 relative overflow-hidden">
        <ParticleBackground audioAmplitude={mockAudioLevel} />

        {/* Left panel */}
        <div className="absolute left-0 top-0 h-full w-[280px] z-10">
          <MemoryPanel memories={memoryFeed} />
        </div>

        {/* Center orb */}
        <div className="absolute inset-0 flex items-center justify-center z-10 pointer-events-none">
          <div className="relative pointer-events-auto flex items-center justify-center">
             <WaveformRing isActive={status === 'listening'} audioStream={null} />
             <NovaOrb status={status} />
          </div>
        </div>

        {/* Right panel */}
        <div className="absolute right-0 top-0 h-full w-[280px] z-10">
          <TaskFeedPanel steps={taskFeed} />
        </div>

        {/* Central Chat Bubbles */}
        <ChatHistory messages={chatHistory} />
      </div>

      {/* Bottom chat bar */}
      <div className="relative w-full z-20">
        <ChatBar 
          status={status} 
          transcript={liveTranscript} 
          toggleMic={toggleMic} 
          sendMessage={sendMessage} 
        />
      </div>
    </div>
  );
}
