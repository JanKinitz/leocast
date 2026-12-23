"use client";

// Alle Figuren auf einen Blick (für Eltern und zum Prüfen), je zehn pro Seite (/figuren?teil=2 …) –
// Browser erlauben nur etwa 16 3D-Flächen gleichzeitig.
import Link from "next/link";
import { useEffect, useState } from "react";
import { FIGURES, FigureTile } from "@/components/Figures";
import { IconBack } from "@/components/Icons";

const PER_PAGE = 10;

export default function FigurenPage() {
  const [teil, setTeil] = useState(1);
  useEffect(() => {
    setTeil(Number(new URLSearchParams(window.location.search).get("teil")) || 1);
  }, []);
  const parts = Array.from({ length: Math.ceil(FIGURES.length / PER_PAGE) }, (_, i) => i + 1);
  const list = FIGURES.slice((teil - 1) * PER_PAGE, teil * PER_PAGE);
  return (
    <main className="page">
      <header className="world-head">
        <Link href="/" onClick={(e) => { if (history.length > 1) { e.preventDefault(); history.back(); } }} className="round-btn back-btn" aria-label="Zurück">
          <IconBack />
        </Link>
        <h1 className="world-title">Alle Figuren</h1>
      </header>
      <div className="pill-bar" style={{ display: "flex", gap: 8, padding: "0 16px 8px" }}>
        {parts.map((n) => (
          <Link
            key={n}
            href={n === 1 ? "/figuren" : `/figuren?teil=${n}`}
            className={`button ${teil === n ? "" : "secondary"}`}
            onClick={() => setTeil(n)}
          >
            {`${(n - 1) * PER_PAGE + 1}–${Math.min(n * PER_PAGE, FIGURES.length)}`}
          </Link>
        ))}
      </div>
      <div className="figure-grid">
        {list.map((f) => (
          <FigureTile key={f.id} figure={f} />
        ))}
      </div>
      <p className="hint" style={{ padding: "0 16px" }}>Zum Ausprobieren einfach antippen.</p>
    </main>
  );
}
