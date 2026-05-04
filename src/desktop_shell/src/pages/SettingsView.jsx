/** Settings View — Agent configuration */
export default function SettingsView() {
  return (
    <div className="p-8 max-w-4xl mx-auto w-full flex flex-col gap-6">
      <h2 className="font-headline text-2xl font-semibold text-on-surface">Settings</h2>

      <section className="bg-surface-container-lowest rounded-xl p-6 outline outline-1 outline-outline-variant/15">
        <h3 className="font-headline text-lg font-semibold text-on-surface mb-4">AI Engine</h3>
        <div className="flex items-center justify-between py-3 border-b border-outline-variant/10">
          <div>
            <p className="font-body text-sm font-medium text-on-surface">Local Model</p>
            <p className="font-body text-xs text-on-surface-variant">Ollama — phi3:mini</p>
          </div>
          <span className="bg-surface-container text-on-surface font-label text-xs font-semibold px-3 py-1 rounded-md">Connected</span>
        </div>
        <div className="flex items-center justify-between py-3">
          <div>
            <p className="font-body text-sm font-medium text-on-surface">Data Retention</p>
            <p className="font-body text-xs text-on-surface-variant">All data stored locally · AES-256-GCM encrypted</p>
          </div>
          <span className="material-symbols-outlined text-primary text-[20px]" style={{ fontVariationSettings: "'FILL' 1" }}>verified_user</span>
        </div>
      </section>

      <section className="bg-surface-container-lowest rounded-xl p-6 outline outline-1 outline-outline-variant/15">
        <h3 className="font-headline text-lg font-semibold text-on-surface mb-4">Connections</h3>
        <div className="flex items-center justify-between py-3">
          <div>
            <p className="font-body text-sm font-medium text-on-surface">Gmail</p>
            <p className="font-body text-xs text-on-surface-variant">OAuth2 token stored locally</p>
          </div>
          <button className="bg-surface-container-high text-primary font-label text-sm font-semibold px-4 py-2 rounded-xl hover:bg-surface-variant transition-colors">Reconnect</button>
        </div>
      </section>

      <section className="bg-surface-container-lowest rounded-xl p-6 outline outline-1 outline-outline-variant/15">
        <h3 className="font-headline text-lg font-semibold text-on-surface mb-4">Danger Zone</h3>
        <button 
          onClick={async () => {
            if (confirm('This will log you out and delete all local profile data. Continue?')) {
              await fetch('http://127.0.0.1:8100/api/auth/logout', { method: 'POST' });
              window.location.reload();
            }
          }}
          className="bg-error-container text-on-error-container font-label text-sm font-semibold px-5 py-2.5 rounded-xl hover:opacity-90 transition-opacity"
        >
          Reset Agent & Logout
        </button>
      </section>
    </div>
  );
}
