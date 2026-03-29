/**
 * useVoice — Custom hook for voice recording and wake word detection.
 */
import { useState, useCallback } from 'react';

export function useVoice() {
    const [isListening, setIsListening] = useState(false);
    const [transcript, setTranscript] = useState('');

    const startListening = useCallback(async () => {
        setIsListening(true);
        // TODO: Connect to backend STT WebSocket
        const result = await window.novaAPI?.startListening();
        return result;
    }, []);

    const stopListening = useCallback(async () => {
        setIsListening(false);
        const result = await window.novaAPI?.stopListening();
        return result;
    }, []);

    return { isListening, transcript, startListening, stopListening };
}
