/** Learning Dashboard — Confidential / Learning placeholder */
export default function LearningDashboard() {
  return (
    <div className="p-8 max-w-4xl mx-auto w-full">
      <section className="bg-surface-container-lowest rounded-xl p-8 outline outline-1 outline-outline-variant/15">
        <h2 className="font-headline text-2xl font-semibold text-on-surface mb-4">Confidential</h2>
        <p className="text-on-surface-variant text-sm">
          Confidential workspace for sensitive documents and communications. 
          This area is encrypted with AES-256-GCM and never leaves your device.
        </p>
      </section>
    </div>
  );
}
