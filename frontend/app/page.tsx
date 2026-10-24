"use client";

/**
 * The supplied index.html remains byte-for-byte preserved as a reference.
 * This instrumented copy appends a local API bridge that hydrates implemented
 * sections from FastAPI while preserving the original demo's UI and navigation.
 */
export default function HomePage() {
  const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
  const demoUrl = `/schoolos-dynamic-demo.html?api=${encodeURIComponent(apiBase)}`;
  return (
    <main style={{ width: "100vw", height: "100dvh", margin: 0, padding: 0, overflow: "hidden" }}>
      <iframe
        title="SchoolOS AI original demo with local database integration"
        src={demoUrl}
        style={{ display: "block", width: "100%", height: "100%", border: 0 }}
        allow="clipboard-read; clipboard-write"
      />
    </main>
  );
}
