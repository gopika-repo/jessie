import { useState, useEffect, useRef, useCallback } from 'react'

export function useNova() {
  const [status, setStatus] = useState('idle')
  const [isConnected, setIsConnected] = useState(false)
  const [taskFeed, setTaskFeed] = useState([])
  const [memoryFeed, setMemoryFeed] = useState([])
  const [chatHistory, setChatHistory] = useState([])
  const [liveTranscript, setLiveTranscript] = useState('')
  const wsRef = useRef(null)
  const reconnectRef = useRef(null)

  const connect = useCallback(() => {
    try {
      if (wsRef.current?.readyState === WebSocket.OPEN) return
      
      const ws = new WebSocket('ws://localhost:8000/ws/nova')
      wsRef.current = ws

      ws.onopen = () => {
        setIsConnected(true)
        if (reconnectRef.current) {
          clearInterval(reconnectRef.current)
          reconnectRef.current = null
        }
      }

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data)
          handleEvent(msg)
        } catch(e) {
          console.error('WS parse error:', e)
        }
      }

      ws.onclose = () => {
        setIsConnected(false)
        setStatus('idle')
        if (!reconnectRef.current) {
          reconnectRef.current = setInterval(connect, 3000)
        }
      }

      ws.onerror = (e) => {
        console.error('WebSocket error:', e)
        setIsConnected(false)
      }
    } catch(e) {
      console.error('Connect error:', e)
    }
  }, [])

  const handleEvent = (msg) => {
    switch(msg.type) {
      case 'idle': setStatus('idle'); break
      case 'wake_detected': 
      case 'recording_start': 
        setStatus('listening')
        setLiveTranscript('')
        break
      case 'transcript':
        setLiveTranscript(msg.text || '')
        break
      case 'thinking':
        setStatus('thinking')
        setTaskFeed(prev => [...prev, {
          type: 'thinking', 
          content: msg.thought || 'Processing...',
          timestamp: new Date().toLocaleTimeString()
        }])
        break
      case 'tool_call':
        setTaskFeed(prev => [...prev, {
          type: 'tool_call',
          content: `${msg.tool}`,
          params: msg.params,
          timestamp: new Date().toLocaleTimeString()
        }])
        break
      case 'tool_result':
        setTaskFeed(prev => [...prev, {
          type: 'tool_result',
          content: msg.result || 'Done',
          timestamp: new Date().toLocaleTimeString()
        }])
        break
      case 'response':
        setStatus('idle')
        setChatHistory(prev => [...prev, {
          role: 'nova',
          text: msg.text || '',
          timestamp: new Date().toLocaleTimeString()
        }])
        setTaskFeed(prev => [...prev, {
          type: 'response',
          content: msg.text || '',
          timestamp: new Date().toLocaleTimeString()
        }])
        break
      case 'speaking':
        setStatus('speaking')
        break
      case 'memory_update':
        setMemoryFeed(msg.memories || [])
        break
      default:
        break
    }
  }

  useEffect(() => {
    connect()
    return () => {
      if (reconnectRef.current) clearInterval(reconnectRef.current)
      if (wsRef.current) wsRef.current.close()
    }
  }, [connect])

  const sendMessage = useCallback((text) => {
    if (!text.trim()) return
    setChatHistory(prev => [...prev, {
      role: 'user',
      text,
      timestamp: new Date().toLocaleTimeString()
    }])
    try {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'user_message', text }))
      } else {
        console.error('WebSocket not connected')
      }
    } catch(e) {
      console.error('Send error:', e)
    }
  }, [])

  const toggleMic = useCallback(() => {
    try {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'toggle_mic' }))
      }
    } catch(e) {
      console.error('Toggle mic error:', e)
    }
  }, [])

  return {
    status, isConnected, taskFeed, memoryFeed,
    chatHistory, liveTranscript,
    sendMessage, toggleMic,
    clearTaskFeed: () => setTaskFeed([]),
    toasts: []
  }
}
