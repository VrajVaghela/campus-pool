"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/pool", label: "Hostel chat" },
  { href: "/radar", label: "Demand radar" },
];

export function Header() {
  const path = usePathname();
  return (
    <header className="border-b border-line bg-paper">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3 sm:px-6">
        <Link href="/" className="flex items-center gap-2 font-display text-xl font-bold tracking-tight">
          <span className="inline-block h-3 w-3 rounded-full bg-orange" aria-hidden />
          Campus Pool
        </Link>
        <nav className="flex items-center gap-1 text-sm font-semibold">
          {links.map((link) => {
            const active = path === link.href;
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`rounded-full px-3 py-1.5 ${active ? "bg-orange-soft text-orange-deep" : "text-ink-soft hover:bg-mist"}`}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>
        <p className="ml-auto text-xs font-semibold text-ink-soft">Private prototype · not a Swiggy product</p>
      </div>
    </header>
  );
}
