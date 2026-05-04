import React from 'react';

export default function TopNavBar() {
  return (
    <header className="sticky top-0 z-40 bg-white/80 backdrop-blur-md flex justify-between items-center w-full px-8 py-3 border-b border-stone-100">
      <div className="flex items-center gap-4">
        <span className="font-headline text-2xl font-black text-stone-900">VA Admin AI</span>
      </div>
      <div className="flex items-center gap-6">
        <div className="relative hidden md:block">
          <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-stone-400 text-[20px]">search</span>
          <input 
            className="pl-10 pr-4 py-2 bg-surface-container-lowest border border-outline-variant/15 focus:border-primary focus:ring-1 focus:ring-primary rounded-xl text-sm font-body w-64 placeholder:text-stone-400 text-on-surface transition-colors outline-none" 
            placeholder="Query Intelligence..." 
            type="text"
          />
        </div>
        <div className="flex items-center gap-4">
          <button className="text-stone-500 hover:text-primary transition-colors relative">
            <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 0" }}>notifications</span>
            <span className="absolute top-0 right-0 w-2 h-2 bg-error rounded-full"></span>
          </button>
          <button className="text-stone-500 hover:text-primary transition-colors">
            <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 0" }}>sensors</span>
          </button>
          <div className="w-8 h-8 rounded-full bg-primary-container text-on-primary-container flex items-center justify-center font-label text-sm font-bold">
            S
          </div>
        </div>
      </div>
    </header>
  );
}
