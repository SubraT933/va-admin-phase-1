/** Calendar View — Daily agenda + scheduling */
export default function CalendarView() {
  return (
    <div className="p-8 max-w-4xl mx-auto w-full">
      <section className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
        <div className="flex items-center justify-between mb-6">
          <h2 className="font-headline text-2xl font-semibold text-on-surface">Calendar</h2>
          <button className="bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold px-5 py-2.5 rounded-xl hover:opacity-90 transition-opacity flex items-center gap-2">
            <span className="material-symbols-outlined text-[18px]">add</span> New Event
          </button>
        </div>
        <p className="text-on-surface-variant text-sm italic">Calendar integration will sync with your Google Calendar once connected.</p>
      </section>
    </div>
  );
}
