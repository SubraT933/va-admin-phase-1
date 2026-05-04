import React from 'react';

export default function Dashboard() {
  return (
    <div className="p-8 max-w-7xl mx-auto w-full flex-1">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Column: Briefing & Actions */}
        <div className="lg:col-span-8 flex flex-col gap-8">
          
          {/* Today's Briefing Summary */}
          <section className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="font-headline text-3xl font-semibold text-on-surface mb-2">Q3 Strategy Sync</h2>
                <div className="flex items-center gap-4 font-label text-xs uppercase tracking-widest text-on-surface-variant">
                  <span className="flex items-center gap-1"><span className="material-symbols-outlined text-[16px]">schedule</span> 08:30 AM EDT</span>
                  <span className="text-outline-variant">•</span>
                  <span className="flex items-center gap-1 text-tertiary-container"><span className="material-symbols-outlined text-[16px]" style={{ fontVariationSettings: "'FILL' 1" }}>trending_up</span> Positive Sentiment</span>
                </div>
              </div>
              <span className="bg-surface-container text-on-surface font-label text-xs font-semibold px-3 py-1 rounded-md">Briefing Generated</span>
            </div>
            
            <div className="font-body text-on-surface-variant leading-relaxed mb-8 space-y-4">
              <p className="font-medium text-on-surface">Key synthesis from overnight global market analysis:</p>
              <ul className="list-none space-y-3">
                <li className="flex gap-3 items-start">
                  <span className="material-symbols-outlined text-primary text-[20px] mt-0.5">check_circle</span>
                  <span>European restructuring completed 2 weeks ahead of schedule; expected $12M Q3 savings now locked.</span>
                </li>
                <li className="flex gap-3 items-start">
                  <span className="material-symbols-outlined text-primary text-[20px] mt-0.5">check_circle</span>
                  <span>Competitor Alpha's delayed product launch presents a 45-day window for accelerated market capture in APAC.</span>
                </li>
                <li className="flex gap-3 items-start">
                  <span className="material-symbols-outlined text-primary text-[20px] mt-0.5">check_circle</span>
                  <span>Supply chain constraints in Taiwan eased by 15%; revised forecast models indicate stable holiday inventory.</span>
                </li>
              </ul>
            </div>
            
            <div className="flex gap-4">
              <button className="bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold px-6 py-2.5 rounded-xl hover:opacity-90 transition-opacity">View full briefing</button>
              <button className="bg-surface-container-high text-primary font-label text-sm font-semibold px-6 py-2.5 rounded-xl hover:bg-surface-variant transition-colors flex items-center gap-2">
                <span className="material-symbols-outlined text-[18px]">download</span> Download PDF
              </button>
            </div>
          </section>

          {/* Pending Actions */}
          <section>
            <div className="flex items-center justify-between mb-6">
              <h3 className="font-headline text-xl font-semibold text-on-surface">Pending Actions</h3>
              <a className="text-primary font-label text-sm font-semibold hover:underline" href="#">View All (12)</a>
            </div>
            <div className="flex flex-col gap-3">
              
              {/* Action Item 1 */}
              <div className="bg-surface-container-lowest rounded-xl p-5 outline outline-1 outline-outline-variant/15 flex items-center justify-between group hover:bg-surface transition-colors">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-full bg-error-container text-error flex items-center justify-center shrink-0">
                    <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>priority_high</span>
                  </div>
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <h4 className="font-body font-semibold text-on-surface">Urgent: Board Deck Review</h4>
                      <span className="bg-surface-dim text-on-surface font-label text-[10px] uppercase tracking-wider px-2 py-0.5 rounded-DEFAULT">Audit Logged</span>
                    </div>
                    <p className="font-body text-sm text-on-surface-variant">From Sarah Jenkins (CFO) • Requires sign-off by 12:00 PM</p>
                  </div>
                </div>
                <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button className="text-primary font-label text-sm font-semibold px-4 py-2 hover:underline">View</button>
                  <button className="text-error font-label text-sm font-semibold px-4 py-2 hover:underline">Reject</button>
                  <button className="bg-primary text-on-primary font-label text-sm font-semibold px-4 py-2 rounded-xl">Approve</button>
                </div>
              </div>

              {/* Action Item 2 */}
              <div className="bg-surface-container-lowest rounded-xl p-5 outline outline-1 outline-outline-variant/15 flex items-center justify-between group hover:bg-surface transition-colors">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-full bg-primary-container/20 text-primary flex items-center justify-center shrink-0">
                    <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>request_quote</span>
                  </div>
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <h4 className="font-body font-semibold text-on-surface">CEO Sign-off: Q4 Marketing Budget</h4>
                      <span className="bg-surface-dim text-on-surface font-label text-[10px] uppercase tracking-wider px-2 py-0.5 rounded-DEFAULT">Audit Logged</span>
                    </div>
                    <p className="font-body text-sm text-on-surface-variant">Requested: $2.4M • Variance: +4% from Q3</p>
                  </div>
                </div>
                <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button className="text-primary font-label text-sm font-semibold px-4 py-2 hover:underline">View</button>
                  <button className="text-error font-label text-sm font-semibold px-4 py-2 hover:underline">Reject</button>
                  <button className="bg-primary text-on-primary font-label text-sm font-semibold px-4 py-2 rounded-xl">Approve</button>
                </div>
              </div>

            </div>
          </section>
        </div>

        {/* Right Column: Calendar & Pulse */}
        <div className="lg:col-span-4 flex flex-col gap-8">
          
          {/* Today's Calendar Strip */}
          <section className="bg-surface-container-lowest rounded-xl p-6 outline outline-1 outline-outline-variant/15">
            <div className="flex items-center justify-between mb-6">
              <h3 className="font-headline text-lg font-semibold text-on-surface">Today's Agenda</h3>
              <button className="text-primary hover:text-primary-container transition-colors">
                <span className="material-symbols-outlined">more_horiz</span>
              </button>
            </div>
            
            <div className="relative before:absolute before:inset-y-0 before:left-[11px] before:w-[2px] before:bg-surface-dim ml-2">
              
              {/* Event 1 */}
              <div className="relative pl-8 pb-6 group">
                <div className="absolute left-0 top-1.5 w-6 h-6 rounded-full bg-surface-container-lowest border-2 border-primary z-10 flex items-center justify-center">
                  <div className="w-2 h-2 rounded-full bg-primary"></div>
                </div>
                <div className="font-label text-xs font-semibold text-primary mb-1">09:00 AM - 10:00 AM</div>
                <h4 className="font-body font-medium text-on-surface mb-1">Executive Management Commitee</h4>
                <div className="flex flex-wrap gap-2 text-xs font-body text-on-surface-variant">
                  <span className="flex items-center gap-1"><span className="material-symbols-outlined text-[14px]">group</span> 8 Attendees</span>
                  <span className="flex items-center gap-1"><span className="material-symbols-outlined text-[14px]">location_on</span> Boardroom A</span>
                </div>
                <a className="inline-flex items-center gap-1 text-primary text-xs font-medium mt-2 hover:underline" href="#">
                  <span className="material-symbols-outlined text-[14px]">description</span> Pre-read Docs attached
                </a>
              </div>

              {/* Event 2 */}
              <div className="relative pl-8 pb-6 group">
                <div className="absolute left-0 top-1.5 w-6 h-6 rounded-full bg-surface-container-lowest border-2 border-surface-dim z-10"></div>
                <div className="font-label text-xs font-semibold text-on-surface-variant mb-1">11:30 AM - 12:30 PM</div>
                <h4 className="font-body font-medium text-on-surface mb-1">Lunch w/ Key Investors</h4>
                <div className="flex flex-wrap gap-2 text-xs font-body text-on-surface-variant">
                  <span className="flex items-center gap-1 text-tertiary"><span className="material-symbols-outlined text-[14px]">directions_car</span> 15m Travel Required</span>
                </div>
              </div>

              {/* Event 3 */}
              <div className="relative pl-8 pb-6 group">
                <div className="absolute left-0 top-1.5 w-6 h-6 rounded-full bg-surface-container-lowest border-2 border-surface-dim z-10"></div>
                <div className="font-label text-xs font-semibold text-on-surface-variant mb-1">02:00 PM - 03:00 PM</div>
                <h4 className="font-body font-medium text-on-surface mb-1">Product Roadmap V2 Review</h4>
                <div className="flex flex-wrap gap-2 text-xs font-body text-on-surface-variant">
                  <span className="flex items-center gap-1"><span className="material-symbols-outlined text-[14px]">videocam</span> Zoom</span>
                </div>
              </div>
              
            </div>
          </section>

          {/* Task Pulse */}
          <section className="bg-surface-container-lowest rounded-xl p-6 outline outline-1 outline-outline-variant/15">
            <h3 className="font-headline text-lg font-semibold text-on-surface mb-6">Task Pulse</h3>
            <div className="grid grid-cols-2 gap-4 mb-6">
              <div className="bg-error-container/30 p-4 rounded-xl flex flex-col items-center justify-center">
                <span className="font-headline text-3xl font-bold text-error mb-1">3</span>
                <span className="font-label text-xs uppercase tracking-wider text-error font-medium">Overdue</span>
              </div>
              <div className="bg-tertiary-container/20 p-4 rounded-xl flex flex-col items-center justify-center">
                <span className="font-headline text-3xl font-bold text-tertiary mb-1">7</span>
                <span className="font-label text-xs uppercase tracking-wider text-tertiary font-medium">At Risk</span>
              </div>
              <div className="col-span-2 bg-surface-container p-4 rounded-xl flex flex-col items-center justify-center">
                <span className="font-headline text-3xl font-bold text-primary mb-1">12</span>
                <span className="font-label text-xs uppercase tracking-wider text-on-surface-variant font-medium">Completed Today</span>
              </div>
            </div>
            <button className="w-full text-center text-primary font-label text-sm font-semibold py-3 hover:bg-surface-variant rounded-xl transition-colors">Go to Tasks</button>
          </section>
          
        </div>
      </div>
    </div>
  );
}
