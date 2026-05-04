/**
 * Setup Page — First-time onboarding (VA Admin style)
 */
import { useState } from 'react';

const API = 'http://127.0.0.1:8100';

export default function SetupPage({ onComplete }) {
  const [step, setStep] = useState(1);
  const [name, setName] = useState('');
  const [company, setCompany] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [gmailStatus, setGmailStatus] = useState(null);

  const saveProfile = async () => {
    if (!name.trim()) { setError('Name is required'); return; }
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API}/api/auth/setup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: name.trim(), company: company.trim() }),
      });
      if (res.ok) setStep(2);
      else setError('Failed to save profile');
    } catch (e) {
      setError('Cannot reach API server. Run: python src/api/server.py');
    }
    setLoading(false);
  };

  const connectGmail = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API}/api/auth/connect-gmail`, { method: 'POST' });
      const data = await res.json();
      if (data.status === 'ok') {
        setGmailStatus(data);
        setStep(3);
      } else if (data.error === 'credentials_missing') {
        setError(data.message);
      } else {
        setError(data.error || 'Gmail connection failed');
      }
    } catch (e) {
      setError('Connection failed. Is the API server running?');
    }
    setLoading(false);
  };

  return (
    <div className="h-screen w-screen flex items-center justify-center bg-background">
      <div className="w-[480px] max-w-[90vw]">

        {/* Logo */}
        <div className="text-center mb-12">
          <h1 className="font-headline italic text-4xl text-stone-900 mb-1">VA Admin</h1>
          <p className="font-label text-[11px] tracking-wider uppercase font-medium text-stone-500">
            Executive Intelligence · 100% Local · Zero Cloud
          </p>
        </div>

        {/* Step Indicators */}
        <div className="flex justify-center gap-6 mb-10">
          {[1, 2, 3].map(s => (
            <div key={s} className="flex items-center gap-2">
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-semibold transition-all duration-300 ${
                step >= s ? 'bg-primary text-on-primary' : 'bg-surface-container-high text-on-surface-variant'
              }`}>
                {step > s ? '✓' : s}
              </div>
              <span className={`text-xs font-label ${step >= s ? 'text-on-surface' : 'text-on-surface-variant'}`}>
                {s === 1 ? 'Profile' : s === 2 ? 'Connect' : 'Ready'}
              </span>
            </div>
          ))}
        </div>

        {/* Step 1: Profile */}
        {step === 1 && (
          <div className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
            <h2 className="font-headline text-xl font-semibold text-on-surface mb-2">Welcome</h2>
            <p className="text-on-surface-variant text-sm mb-6">
              Your AI agent runs entirely on this device. No data ever leaves your computer.
            </p>
            <div className="flex flex-col gap-4">
              <div>
                <label className="font-label text-xs text-on-surface-variant block mb-1">Your Name</label>
                <input 
                  className="w-full px-4 py-2.5 bg-surface-container-lowest border border-outline-variant/30 rounded-xl text-sm text-on-surface placeholder:text-stone-400 focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-colors"
                  placeholder="e.g. Subrat Singh" value={name}
                  onChange={e => setName(e.target.value)} onKeyDown={e => e.key === 'Enter' && saveProfile()} 
                />
              </div>
              <div>
                <label className="font-label text-xs text-on-surface-variant block mb-1">Company (optional)</label>
                <input 
                  className="w-full px-4 py-2.5 bg-surface-container-lowest border border-outline-variant/30 rounded-xl text-sm text-on-surface placeholder:text-stone-400 focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-colors"
                  placeholder="e.g. Acme Corp" value={company}
                  onChange={e => setCompany(e.target.value)} onKeyDown={e => e.key === 'Enter' && saveProfile()} 
                />
              </div>
              <button 
                className="w-full py-3 bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold rounded-xl hover:opacity-90 transition-opacity disabled:opacity-50"
                onClick={saveProfile} disabled={loading}
              >
                {loading ? 'Saving...' : 'Continue →'}
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Gmail */}
        {step === 2 && (
          <div className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
            <h2 className="font-headline text-xl font-semibold text-on-surface mb-2">Connect Your Email</h2>
            <p className="text-on-surface-variant text-sm mb-6">
              Sign in with Google to let the agent read and draft replies on your real emails.
              Your credentials are stored locally — never sent to any server.
            </p>
            <button 
              className="w-full py-3 bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold rounded-xl hover:opacity-90 transition-opacity flex items-center justify-center gap-2 disabled:opacity-50"
              onClick={connectGmail} disabled={loading}
            >
              <span className="material-symbols-outlined text-[18px]">mail</span>
              {loading ? 'Waiting for Google sign-in...' : 'Sign in with Google'}
            </button>
            {loading && (
              <p className="text-primary text-xs text-center mt-3">
                A browser window has opened. Sign in with your Google account and grant access.
              </p>
            )}
            <button 
              className="w-full py-2.5 mt-3 text-on-surface-variant font-label text-sm hover:bg-surface-variant rounded-xl transition-colors"
              onClick={() => onComplete()} disabled={loading}
            >
              Skip for now
            </button>
          </div>
        )}

        {/* Step 3: Ready */}
        {step === 3 && (
          <div className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15 text-center">
            <div className="w-16 h-16 bg-primary/10 text-primary rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="material-symbols-outlined text-[32px]" style={{ fontVariationSettings: "'FILL' 1" }}>check_circle</span>
            </div>
            <h2 className="font-headline text-xl font-semibold text-on-surface mb-2">
              You're all set, {name}
            </h2>
            <p className="text-on-surface-variant text-sm mb-1">
              Connected as <strong>{gmailStatus?.email}</strong>
            </p>
            <p className="text-on-surface-variant text-xs mb-6">
              Your agent will fetch your real emails and process them with AI.
              Everything stays on this device.
            </p>
            <button 
              className="w-full py-3 bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold rounded-xl hover:opacity-90 transition-opacity"
              onClick={() => onComplete()}
            >
              Launch Agent →
            </button>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="mt-4 p-4 rounded-xl bg-error-container text-on-error-container text-xs whitespace-pre-wrap leading-relaxed">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
