"use client";

import { useEffect, useState } from "react";

const roleNames: Record<string, string> = {
  principal: "Principal",
  teacher: "Teacher",
  student: "Student",
  parent: "Parent",
};

export default function WorkspacePage() {
  const [role, setRole] = useState("principal");
  const [roleReady, setRoleReady] = useState(false);
  const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

  useEffect(() => {
    const selected = new URLSearchParams(window.location.search).get("role") || "principal";
    setRole(roleNames[selected] ? selected : "principal");
    setRoleReady(true);
  }, []);

  function returnToBrand() {
    try { window.localStorage.removeItem("schoolos.access_token"); } catch {}
    window.location.href = "/#roles";
  }

  const demoUrl = `/schoolos-dynamic-demo.html?api=${encodeURIComponent(apiBase)}&role=${encodeURIComponent(role)}`;

  return (
    <main className="workspace-shell">
      <header className="workspace-topbar">
        <button className="workspace-back" onClick={returnToBrand}><span>←</span> Back to SchoolOS experience</button>
        <div className="workspace-current"><span className="workspace-status-dot" /> LIVE ROLE DEMO <b>{roleNames[role]}</b></div>
        <a className="workspace-brand" href="/#roles"><span>S</span> SchoolOS <b>AI</b></a>
      </header>
      {roleReady ? <iframe title={`SchoolOS ${roleNames[role]} role workspace`} src={demoUrl} className="workspace-frame" allow="clipboard-read; clipboard-write" /> : <div className="workspace-loading">Preparing your SchoolOS role workspace…</div>}
    </main>
  );
}
