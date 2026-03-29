/**
 * NOVA — Shared TypeScript Types: MCP Protocol Messages
 */

export interface MCPToolCall {
    server: string;
    tool_name: string;
    arguments: Record<string, unknown>;
}

export interface MCPToolResult {
    success: boolean;
    result?: Record<string, unknown>;
    error?: string;
    timestamp?: string;
}

export interface MCPToolDefinition {
    name: string;
    description: string;
    inputSchema: {
        type: 'object';
        properties: Record<string, { type: string; description?: string }>;
        required?: string[];
    };
}

export interface MCPServerInfo {
    name: string;
    port: number;
    tools: MCPToolDefinition[];
    status: 'online' | 'offline' | 'error';
}
