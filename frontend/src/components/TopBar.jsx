import { useState, useEffect } from 'react';
import { novaApi } from '../services/novaApi';

export default function TopBar({ status = 'idle', isConnected = false }) {
  const [time, setTime] = useState(new Date().toLocaleTimeString());
  const [uptimeStr, setUptimeStr] = useState('00:00:00');
  const [servicesOnline, setServicesOnline] = useState(false);
  const [retryCountdown, setRetryCountdown] = useState(0);
  const [llmModel, setLlmModel] = useState('llama3.2');

  useEffect(() => {
    // Clock & Uptime
    const startTime = Date.now();
    const interval = setInterval(() => {
      setTime(new Date().toLocaleTimeString());
      const diff = Math.floor((Date.now() - startTime) / 1000);
      const h = String(Math.floor(diff / 3600)).padStart(2, '0');
      const m = String(Math.floor((diff % 3600) / 60)).padStart(2, '0');
      const s = String(diff % 60).padStart(2, '0');
      setUptimeStr(`${h}:${m}:${s}`);
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    // Poll /api/status loop
    const pollStatus = async () => {
      const result = await novaApi.fetchStatus();
      setServicesOnline(!result.offline);
    };
    pollStatus();
    const pollInterval = setInterval(pollStatus, 5000);
    return () => clearInterval(pollInterval);
  }, []);

  useEffect(() => {
    // Retry countdown logic when disconnected
    let countdownInterval;
    if (!isConnected) {
      setRetryCountdown(3);
      countdownInterval = setInterval(() => {
        setRetryCountdown(prev => (prev > 0 ? prev - 1 : 3));
      }, 1000);
    } else {
      setRetryCountdown(0);
    }
    return () => clearInterval(countdownInterval);
  }, [isConnected]);

  useEffect(() => {
    fetch('http://localhost:11434/api/tags')
      .then(r => r.json())
      .then(data => {
        const models = data?.models
        if (models && models.length > 0) {
          setLlmModel(models[0].name)
        }
      })
      .catch(() => setLlmModel('offline'))
  }, []);

  const getStatusDisplay = () => {
    switch (status) {
      case 'listening':
        return <span className="text-green-400 animate-pulse font-mono tracking-widest text-xs">● LISTENING</span>;
      case 'thinking':
        return <span className="text-amber-400 font-mono tracking-widest text-xs flex items-center gap-2"><span className="animate-spin inline-block">◌</span> PROCESSING</span>;
      case 'speaking':
        return <span className="text-cyan-400 font-mono tracking-widest text-xs">◉ SPEAKING</span>;
      default:
        return <span className="text-gray-400 font-mono tracking-widest text-xs">● STANDBY</span>;
    }
  };

  return (
    <div className="w-full h-12 bg-black/40 backdrop-blur border-b border-white/5 flex items-center justify-between px-6 shadow-md z-20">
      <div className="flex items-center gap-4 basis-1/3">
        <h1 className="font-['Orbitron'] text-cyan-400 tracking-[0.3em] font-bold text-lg">NOVA</h1>
        
        {/* Connection status */}
        {isConnected ? (
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-green-500/20 bg-green-500/10">
            <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-green-400 text-[10px] tracking-wider uppercase font-mono">CONNECTED</span>
          </div>
        ) : (
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-red-500/20 bg-red-500/10">
            <span className="w-1.5 h-1.5 rounded-full bg-red-500" />
            <span className="text-red-400 text-[10px] tracking-wider uppercase font-mono">
              DISCONNECTED (Retry in {retryCountdown}s)
            </span>
          </div>
        )}

        {/* LLM Status */}
        {llmModel ? (
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-green-500/20 bg-emerald-900/30">
            <span className="text-green-400 text-[10px] uppercase font-mono tracking-wide">LLM: {llmModel}</span>
          </div>
        ) : (
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-red-500/20 bg-red-900/30">
            <span className="text-red-400 text-[10px] uppercase font-mono tracking-wide">LLM: OFFLINE</span>
          </div>
        )}

      </div>
      
      <div className="flex items-center justify-center basis-1/3 bg-black/50 border border-white/10 px-4 py-1 rounded-full shadow-inner">
        {getStatusDisplay()}
      </div>

      <div className="flex items-center justify-end gap-6 basis-1/3 font-mono text-[11px] text-gray-400">
        <div className="flex items-center gap-2">
           <span className={`w-1.5 h-1.5 rounded-full ${servicesOnline ? 'bg-cyan-500' : 'bg-gray-600'}`} title="API Services" />
           <span>SERVICES</span>
        </div>
        <div className="flex items-center gap-2">
          <span>UPTIME</span>
          <span className="text-gray-200">{uptimeStr}</span>
        </div>
        <div className="flex items-center gap-2 text-cyan-500/80">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span className="text-cyan-100/90 tracking-wider text-xs">{time}</span>
        </div>
      </div>
    </div>
  );
}
