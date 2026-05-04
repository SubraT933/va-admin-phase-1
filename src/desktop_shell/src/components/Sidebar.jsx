import React from 'react';

const MAIN_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: 'dashboard' },
  { id: 'briefings', label: 'Briefing', icon: 'menu_book' },
  { id: 'mail',      label: 'Emails', icon: 'mail' },
  { id: 'calendar',  label: 'Calendar', icon: 'calendar_month' },
  { id: 'tasks',     label: 'Tasks', icon: 'assignment' },
];

const BOTTOM_ITEMS = [
  { id: 'confidential', label: 'Confidential', icon: 'security' },
  { id: 'settings', label: 'Settings', icon: 'settings_suggest' },
];

export default function Sidebar({ activePage, onNavigate }) {
  return (
    <nav className="h-screen w-64 fixed left-0 top-0 overflow-y-auto bg-stone-50 flex flex-col py-10 px-6 border-r border-stone-200/10 z-50">
      <div className="mb-10">
        <h1 className="font-headline italic text-3xl text-stone-900 mb-1">VA Admin</h1>
        <p className="font-label text-[11px] tracking-wider uppercase font-medium text-stone-500">Executive Intelligence</p>
      </div>
      
      <button className="mb-8 w-full py-3 px-4 bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold rounded-xl hover:opacity-90 transition-opacity flex items-center justify-center gap-2">
        <span className="material-symbols-outlined text-[20px]" style={{ fontVariationSettings: "'FILL' 1" }}>add</span>
        New Intelligence Report
      </button>

      <ul className="flex flex-col gap-1 flex-grow">
        {MAIN_ITEMS.map(item => {
          const isActive = activePage === item.id;
          return (
            <li key={item.id}>
              <a 
                href="#" 
                onClick={(e) => { e.preventDefault(); onNavigate(item.id); }}
                className={isActive 
                  ? "bg-blue-50/50 text-blue-800 font-semibold rounded-md p-3 flex items-center gap-3 font-label text-[11px] tracking-wider uppercase transition-transform ease-out" 
                  : "text-stone-600 p-3 flex items-center gap-3 font-label text-[11px] tracking-wider uppercase hover:bg-stone-200/40 transition-all duration-200 rounded-md"
                }
              >
                <span className="material-symbols-outlined text-[20px]">{item.icon}</span>
                {item.label}
              </a>
            </li>
          );
        })}
      </ul>

      <ul className="flex flex-col gap-1 mt-auto pt-6 border-t border-stone-200/10">
        {BOTTOM_ITEMS.map(item => {
          const isActive = activePage === item.id;
          return (
            <li key={item.id}>
              <a 
                href="#" 
                onClick={(e) => { e.preventDefault(); onNavigate(item.id); }}
                className={isActive 
                  ? "bg-blue-50/50 text-blue-800 font-semibold rounded-md p-3 flex items-center gap-3 font-label text-[11px] tracking-wider uppercase transition-transform ease-out" 
                  : "text-stone-600 p-3 flex items-center gap-3 font-label text-[11px] tracking-wider uppercase hover:bg-stone-200/40 transition-all duration-200 rounded-md"
                }
              >
                <span className="material-symbols-outlined text-[20px]">{item.icon}</span>
                {item.label}
              </a>
            </li>
          );
        })}
        <li>
          <button 
            onClick={async () => {
              await fetch('http://127.0.0.1:8100/api/auth/logout', { method: 'POST' });
              window.location.reload();
            }}
            className="w-full text-stone-600 p-3 flex items-center gap-3 font-label text-[11px] tracking-wider uppercase hover:text-error hover:bg-error-container/20 transition-all duration-200 rounded-md"
          >
            <span className="material-symbols-outlined text-[20px]">logout</span>
            Logout
          </button>
        </li>
      </ul>
    </nav>
  );
}
