/**
 * useMemory — Custom hook for interacting with NOVA's persistent memory.
 */
import { useState, useCallback } from 'react';
import { apiClient } from '@services/apiClient';

export function useMemory() {
    const [memories, setMemories] = useState([]);
    const [isLoading, setIsLoading] = useState(false);

    const searchMemory = useCallback(async (query) => {
        setIsLoading(true);
        try {
            const results = await apiClient.get(`/api/memory/search?q=${encodeURIComponent(query)}`);
            setMemories(results);
            return results;
        } finally {
            setIsLoading(false);
        }
    }, []);

    const addMemory = useCallback(async (memory) => {
        const result = await apiClient.post('/api/memory', memory);
        setMemories((prev) => [result, ...prev]);
        return result;
    }, []);

    return { memories, isLoading, searchMemory, addMemory };
}
