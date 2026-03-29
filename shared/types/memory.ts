/**
 * NOVA — Shared TypeScript Types: Memory Records
 */

export type MemoryCategory = 'contact' | 'preference' | 'habit' | 'interaction' | 'general';

export interface MemoryRecord {
    id: string;
    content: string;
    category: MemoryCategory;
    metadata?: Record<string, unknown>;
    created_at?: string;
    score?: number;
}

export interface MemorySearchResult {
    id: string;
    content: string;
    category: MemoryCategory;
    score: number;
    metadata?: Record<string, unknown>;
}

export interface Contact {
    id: string;
    name: string;
    phone?: string;
    email?: string;
    notes?: string;
}

export interface UserPreference {
    key: string;
    value: string;
    updated_at?: string;
}
