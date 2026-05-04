/**
 * Mail Review — Connected to CEO's real Gmail
 * Fetches actual inbox, AI classifies & drafts replies
 * Background auto-fetch every 5 hours + manual trigger
 */
import { useState, useEffect } from 'react';

const API = 'http://127.0.0.1:8100';

function timeAgo(isoString) {
  if (!isoString) return 'Never';
  const diff = Date.now() - new Date(isoString).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'Just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export default function MailReview({ authInfo }) {
  const [emails, setEmails] = useState([]);
  const [processing, setProcessing] = useState(false);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [error, setError] = useState(null);
  const [emailCount, setEmailCount] = useState(10);
  const [lastFetched, setLastFetched] = useState(null);

  const fetchStatus = async () => {
    try {
      const res = await fetch(`${API}/api/mails/status`);
      const data = await res.json();
      setLastFetched(data.last_fetched_at);
    } catch (e) { /* silent */ }
  };

  const fetchProcessed = async () => {
    try {
      const res = await fetch(`${API}/api/mails`);
      const data = await res.json();
      setEmails(data.emails || []);
    } catch (e) { /* silent */ }
  };

  const fetchAndProcess = async () => {
    setProcessing(true);
    setError(null);
    try {
      const res = await fetch(`${API}/api/mails/process?max_results=${emailCount}`, {
        method: 'POST',
      });
      const data = await res.json();
      if (data.last_fetched_at) {
        setLastFetched(data.last_fetched_at);
      }
      fetchProcessed();
    } catch (e) {
      setError('Cannot reach API server');
    }
    setProcessing(false);
  };

  useEffect(() => {
    fetchStatus();
    fetchProcessed();
    // Poll for status updates every 30 seconds
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-8 max-w-5xl mx-auto w-full flex flex-col gap-6">
      
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-headline text-2xl font-semibold text-on-surface">Emails</h2>
          <div className="flex items-center gap-3 mt-1">
            <span className="font-label text-xs text-on-surface-variant flex items-center gap-1">
              <span className="material-symbols-outlined text-[14px]">schedule</span>
              Last fetched: <span className="font-semibold">{timeAgo(lastFetched)}</span>
            </span>
            <span className="font-label text-[10px] uppercase tracking-wider text-on-surface-variant bg-surface-container px-2 py-0.5 rounded">
              Auto-fetch every 5h
            </span>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <select 
            value={emailCount} 
            onChange={e => setEmailCount(Number(e.target.value))}
            className="px-3 py-2 bg-surface-container-lowest border border-outline-variant/15 rounded-xl text-sm font-body text-on-surface outline-none"
          >
            <option value={5}>5 emails</option>
            <option value={10}>10 emails</option>
            <option value={25}>25 emails</option>
          </select>
          <button 
            onClick={fetchAndProcess} 
            disabled={processing}
            className="bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold px-5 py-2.5 rounded-xl hover:opacity-90 transition-opacity flex items-center gap-2 disabled:opacity-50"
          >
            <span className={`material-symbols-outlined text-[18px] ${processing ? 'animate-spin' : ''}`}>
              {processing ? 'sync' : 'mail'}
            </span>
            {processing ? 'Processing...' : 'Fetch & Process'}
          </button>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="p-4 rounded-xl bg-error-container text-on-error-container text-sm">
          {error}
        </div>
      )}

      {/* Empty state */}
      {emails.length === 0 && !processing && (
        <section className="bg-surface-container-lowest rounded-xl p-12 outline outline-1 outline-outline-variant/15 text-center">
          <div className="w-16 h-16 bg-primary-container/20 text-primary rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="material-symbols-outlined text-[32px]">inbox</span>
          </div>
          <h3 className="font-headline text-lg font-semibold text-on-surface mb-2">No Emails Processed Yet</h3>
          <p className="text-on-surface-variant text-sm mb-2">Click "Fetch & Process" to pull your latest emails, or wait for the next automatic fetch.</p>
          <p className="text-on-surface-variant text-xs">
            Automatic fetch runs every <strong>5 hours</strong> when Gmail is connected.
          </p>
        </section>
      )}

      {/* Email List */}
      {emails.length > 0 && (
        <div className="flex flex-col gap-3">
          {emails.map((email, i) => (
            <div 
              key={email.id || i}
              className={`bg-surface-container-lowest rounded-xl p-5 outline outline-1 outline-outline-variant/15 cursor-pointer group hover:bg-surface transition-colors ${selectedEmail?.id === email.id ? 'ring-2 ring-primary' : ''}`}
              onClick={() => setSelectedEmail(email)}
            >
              <div className="flex items-center gap-4">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 ${
                  email.classification?.intent === 'requires_action' 
                    ? 'bg-error-container text-error' 
                    : 'bg-primary-container/20 text-primary'
                }`}>
                  <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>
                    {email.classification?.intent === 'requires_action' ? 'priority_high' : 'mail'}
                  </span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <h4 className="font-body font-semibold text-on-surface truncate">{email.subject || 'No Subject'}</h4>
                    {email.classification?.intent && (
                      <span className="bg-surface-dim text-on-surface font-label text-[10px] uppercase tracking-wider px-2 py-0.5 rounded shrink-0">
                        {email.classification.intent === 'requires_action' ? 'Action Required' : 'Info'}
                      </span>
                    )}
                  </div>
                  <p className="font-body text-sm text-on-surface-variant truncate">
                    From {email.from || email.sender_name || 'Unknown'} • {email.snippet || ''}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Selected Email Detail */}
      {selectedEmail && (
        <section className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="font-headline text-xl font-semibold text-on-surface mb-1">{selectedEmail.subject}</h3>
              <p className="text-on-surface-variant text-sm">From: {selectedEmail.from || selectedEmail.sender_name}</p>
            </div>
            <button onClick={() => setSelectedEmail(null)} className="text-on-surface-variant hover:text-on-surface">
              <span className="material-symbols-outlined">close</span>
            </button>
          </div>
          
          <div className="p-4 bg-surface-container rounded-xl text-on-surface text-sm leading-relaxed mb-6 whitespace-pre-wrap">
            {selectedEmail.body || selectedEmail.snippet || 'No content available'}
          </div>
          
          {selectedEmail.draft && (
            <div>
              <h4 className="font-label text-xs uppercase tracking-wider text-on-surface-variant mb-2">AI Draft Reply</h4>
              <div className="p-4 bg-primary-fixed/20 border border-primary/10 rounded-xl text-on-surface text-sm leading-relaxed">
                {selectedEmail.draft}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
