/**
 * Utility constants and formatters for NOVA frontend.
 */

export const NOVA_VERSION = '1.0.0';

export function formatTimestamp(date) {
    return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false,
    }).format(date instanceof Date ? date : new Date(date));
}

export function formatRelativeTime(date) {
    const now = Date.now();
    const diff = now - new Date(date).getTime();
    const seconds = Math.floor(diff / 1000);

    if (seconds < 5) return 'Just now';
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    return `${hours}h ago`;
}

export function truncate(str, maxLength = 80) {
    if (str.length <= maxLength) return str;
    return str.slice(0, maxLength - 3) + '…';
}
