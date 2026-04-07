import { Component } from 'react'

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }
  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }
  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          background: '#030712', color: '#06b6d4', 
          height: '100vh', display: 'flex', flexDirection: 'column',
          alignItems: 'center', justifyContent: 'center',
          fontFamily: 'monospace', padding: '2rem'
        }}>
          <h1 style={{fontSize: '2rem', marginBottom: '1rem'}}>NOVA ERROR</h1>
          <pre style={{
            background: '#0f172a', padding: '1rem', borderRadius: '8px',
            color: '#f87171', maxWidth: '800px', overflow: 'auto',
            fontSize: '12px', whiteSpace: 'pre-wrap'
          }}>
            {this.state.error?.toString()}
            {'\n\n'}
            {this.state.error?.stack}
          </pre>
          <button 
            onClick={() => window.location.reload()}
            style={{
              marginTop: '2rem', padding: '0.75rem 2rem',
              background: '#06b6d4', color: '#000', 
              border: 'none', borderRadius: '8px',
              cursor: 'pointer', fontSize: '1rem'
            }}
          >
            Restart NOVA
          </button>
        </div>
      )
    }
    return this.props.children
  }
}
