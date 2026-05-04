import React from 'react';

/**
 * AgentCore — Futuristic minimal visualization of the AI processing
 * Statuses: 'idle' | 'processing' | 'done'
 */
export default function AgentCore({ status = 'idle' }) {
  const isProcessing = status === 'processing';
  const isDone = status === 'done';

  return (
    <div style={{
      position: 'relative',
      width: '120px',
      height: '120px',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      margin: '0 auto',
      animation: isProcessing ? 'breathe 1.5s infinite ease-in-out' : 'none'
    }}>
      {/* Outer Glow Ring */}
      <div style={{
        position: 'absolute',
        inset: -10,
        borderRadius: '50%',
        background: `radial-gradient(circle, ${isProcessing ? 'rgba(99, 102, 241, 0.4)' : isDone ? 'rgba(34, 197, 94, 0.2)' : 'rgba(161, 161, 170, 0.1)'} 0%, transparent 70%)`,
        opacity: isProcessing ? 1 : 0.5,
        transition: 'all 0.5s ease'
      }} />

      {/* Orbit 1 */}
      <svg width="100%" height="100%" viewBox="0 0 100 100" style={{
        position: 'absolute',
        animation: `spin-slow ${isProcessing ? '2s' : '10s'} linear infinite`,
        opacity: 0.6
      }}>
        <circle cx="50" cy="50" r="45" fill="none" stroke="currentColor" strokeWidth="0.5" strokeDasharray="4 8" 
          color={isProcessing ? 'var(--color-accent)' : isDone ? 'var(--color-success)' : 'var(--color-text-muted)'} />
      </svg>

      {/* Orbit 2 */}
      <svg width="100%" height="100%" viewBox="0 0 100 100" style={{
        position: 'absolute',
        animation: `spin-fast ${isProcessing ? '1s' : '15s'} linear infinite reverse`,
        opacity: 0.8
      }}>
        <circle cx="50" cy="50" r="35" fill="none" stroke="currentColor" strokeWidth="1" strokeDasharray="30 20 10 20" 
          color={isProcessing ? 'var(--color-accent-hover)' : isDone ? 'var(--color-success)' : 'var(--color-text-secondary)'} />
      </svg>

      {/* Core Body */}
      <div style={{
        width: isProcessing ? '40px' : '30px',
        height: isProcessing ? '40px' : '30px',
        borderRadius: '50%',
        background: isProcessing ? 'var(--color-accent)' : isDone ? 'var(--color-success)' : 'var(--color-bg-elevated)',
        boxShadow: isProcessing ? '0 0 20px var(--color-accent)' : 'inset 0 0 10px rgba(0,0,0,0.5)',
        border: `1px solid ${isProcessing ? 'transparent' : 'var(--color-surface-border)'}`,
        transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
        zIndex: 1
      }} />
      
      {/* Pulse effect when processing */}
      {isProcessing && (
        <div style={{
          position: 'absolute',
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: 'var(--color-accent)',
          animation: 'pulse-ring 1s cubic-bezier(0.215, 0.61, 0.355, 1) infinite',
          zIndex: 0
        }} />
      )}
    </div>
  );
}
