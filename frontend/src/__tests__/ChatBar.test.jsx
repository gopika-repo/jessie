/**
 * NOVA — ChatBar Component Tests
 * Tests input, mic toggle, send button, state-aware behavior, and form submission.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChatBar from '@components/ChatBar';
import { useNovaStore } from '@store/novaStore';

describe('ChatBar', () => {
    beforeEach(() => {
        useNovaStore.setState({
            novaState: 'idle',
            isListening: false,
        });
    });

    it('renders the chat bar form', () => {
        render(<ChatBar />);
        expect(document.getElementById('chatbar')).toBeInTheDocument();
    });

    it('renders mic button', () => {
        render(<ChatBar />);
        expect(screen.getByLabelText('Toggle voice input')).toBeInTheDocument();
    });

    it('renders text input with idle placeholder', () => {
        render(<ChatBar />);
        expect(screen.getByPlaceholderText(/Ask NOVA anything/i)).toBeInTheDocument();
    });

    it('renders send button', () => {
        render(<ChatBar />);
        expect(screen.getByLabelText('Send command')).toBeInTheDocument();
    });

    it('renders Ready status indicator in idle state', () => {
        render(<ChatBar />);
        expect(screen.getByText('Ready')).toBeInTheDocument();
    });

    it('shows Listening status when novaState is listening', () => {
        useNovaStore.setState({ novaState: 'listening', isListening: true });
        render(<ChatBar />);
        expect(screen.getByText('Listening')).toBeInTheDocument();
    });

    it('shows Processing status when novaState is thinking', () => {
        useNovaStore.setState({ novaState: 'thinking' });
        render(<ChatBar />);
        expect(screen.getByText('Processing')).toBeInTheDocument();
    });

    it('shows Speaking status when novaState is speaking', () => {
        useNovaStore.setState({ novaState: 'speaking' });
        render(<ChatBar />);
        expect(screen.getByText('Speaking')).toBeInTheDocument();
    });

    it('updates placeholder when listening', () => {
        useNovaStore.setState({ novaState: 'listening', isListening: true });
        render(<ChatBar />);
        expect(screen.getByPlaceholderText(/Listening/i)).toBeInTheDocument();
    });

    it('disables input when thinking', () => {
        useNovaStore.setState({ novaState: 'thinking' });
        render(<ChatBar />);
        expect(document.getElementById('command-field')).toBeDisabled();
    });

    it('disables input when speaking', () => {
        useNovaStore.setState({ novaState: 'speaking' });
        render(<ChatBar />);
        expect(document.getElementById('command-field')).toBeDisabled();
    });

    it('enables input in idle state', () => {
        render(<ChatBar />);
        expect(document.getElementById('command-field')).not.toBeDisabled();
    });

    it('send button is disabled when input is empty', () => {
        render(<ChatBar />);
        expect(screen.getByLabelText('Send command')).toBeDisabled();
    });

    it('send button is enabled when input has text', async () => {
        const user = userEvent.setup();
        render(<ChatBar />);
        await user.type(document.getElementById('command-field'), 'hello');
        expect(screen.getByLabelText('Send command')).not.toBeDisabled();
    });

    it('mic button toggles listening state', () => {
        render(<ChatBar />);
        expect(useNovaStore.getState().isListening).toBe(false);
        fireEvent.click(screen.getByLabelText('Toggle voice input'));
        expect(useNovaStore.getState().isListening).toBe(true);
    });

    it('mic button toggles back to not listening', () => {
        useNovaStore.setState({ isListening: true, novaState: 'listening' });
        render(<ChatBar />);
        fireEvent.click(screen.getByLabelText('Toggle voice input'));
        expect(useNovaStore.getState().isListening).toBe(false);
    });

    it('mic button gets active class when listening', () => {
        useNovaStore.setState({ isListening: true, novaState: 'listening' });
        const { container } = render(<ChatBar />);
        expect(container.querySelector('.chatbar__mic--active')).toBeInTheDocument();
    });

    it('clears input after form submission', async () => {
        const user = userEvent.setup();
        render(<ChatBar />);
        const input = document.getElementById('command-field');
        await user.type(input, 'test command');
        fireEvent.submit(document.getElementById('chatbar'));
        expect(input.value).toBe('');
    });

    it('does not submit empty input', () => {
        const spy = vi.spyOn(useNovaStore.getState(), 'sendCommand');
        render(<ChatBar />);
        fireEvent.submit(document.getElementById('chatbar'));
        expect(spy).not.toHaveBeenCalled();
        spy.mockRestore();
    });

    it('applies correct status CSS class per state', () => {
        useNovaStore.setState({ novaState: 'thinking' });
        const { container } = render(<ChatBar />);
        expect(container.querySelector('.chatbar__status--thinking')).toBeInTheDocument();
    });
});
