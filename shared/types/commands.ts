/**
 * NOVA — Shared TypeScript Types: Commands & Responses
 */

export interface CommandInput {
    text: string;
    source: 'text' | 'voice';
    context?: Record<string, unknown>;
    timestamp?: string;
}

export interface CommandResponse {
    text: string;
    action_taken?: string;
    status: 'success' | 'error' | 'not_implemented';
    metadata?: Record<string, unknown>;
}

export interface Intent {
    category: 'browser' | 'whatsapp' | 'notes' | 'files' | 'system' | 'calendar' | 'chat';
    action: string;
    parameters: Record<string, unknown>;
    confidence: number;
    response?: string;
}
