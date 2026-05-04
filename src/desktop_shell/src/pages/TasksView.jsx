/** Tasks View — Task management & pulse */
export default function TasksView() {
  return (
    <div className="p-8 max-w-4xl mx-auto w-full">
      <section className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
        <div className="flex items-center justify-between mb-6">
          <h2 className="font-headline text-2xl font-semibold text-on-surface">Tasks</h2>
          <button className="bg-gradient-to-r from-primary to-primary-container text-on-primary font-label text-sm font-semibold px-5 py-2.5 rounded-xl hover:opacity-90 transition-opacity flex items-center gap-2">
            <span className="material-symbols-outlined text-[18px]">add</span> New Task
          </button>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="bg-error-container/30 p-4 rounded-xl flex flex-col items-center justify-center">
            <span className="font-headline text-3xl font-bold text-error mb-1">3</span>
            <span className="font-label text-xs uppercase tracking-wider text-error font-medium">Overdue</span>
          </div>
          <div className="bg-tertiary-container/20 p-4 rounded-xl flex flex-col items-center justify-center">
            <span className="font-headline text-3xl font-bold text-tertiary mb-1">7</span>
            <span className="font-label text-xs uppercase tracking-wider text-tertiary font-medium">At Risk</span>
          </div>
          <div className="bg-surface-container p-4 rounded-xl flex flex-col items-center justify-center">
            <span className="font-headline text-3xl font-bold text-primary mb-1">12</span>
            <span className="font-label text-xs uppercase tracking-wider text-on-surface-variant font-medium">Completed</span>
          </div>
        </div>

        <p className="text-on-surface-variant text-sm italic">Task tracking will populate once workflows are executed.</p>
      </section>
    </div>
  );
}
