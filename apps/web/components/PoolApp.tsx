"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { api, rupee } from "@/lib/api";
import type { Room } from "@/lib/types";

const LINES = [
  { id: "diya", text: "Late night? I'm in. Veg, under ₹150. Craving a paneer roll." },
  { id: "aarav", text: "Biryani for me. Non-veg, budget ₹200." },
  { id: "kabir", text: "Egg roll sounds good. Egg is fine, around ₹120." },
  { id: "you", text: "Veg manchurian please, budget ₹160. That's everyone, let's go." },
];

function dietClass(label: string): string {
  if (label === "Veg") return "text-veg";
  if (label === "Egg") return "text-egg";
  return "text-meat";
}

export function PoolApp() {
  const [room, setRoom] = useState<Room | null>(null);
  const [shown, setShown] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speaker, setSpeaker] = useState("diya");
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [confirmNote, setConfirmNote] = useState("");
  const timer = useRef<number | null>(null);

  useEffect(() => {
    let cancel = false;
    api<Room>("/api/pool/rooms", { method: "POST", body: "{}" })
      .then((next) => {
        if (!cancel) setRoom(next);
      })
      .catch((err: Error) => {
        if (!cancel) setError(err.message);
      });
    return () => {
      cancel = true;
      if (timer.current) window.clearInterval(timer.current);
    };
  }, []);

  function reveal(next: Room) {
    if (timer.current) window.clearInterval(timer.current);
    setRoom(next);
    setShown(0);
    setConfirmNote("");
    setPlaying(true);
    let count = 0;
    timer.current = window.setInterval(() => {
      count += 1;
      setShown(count);
      if (count >= next.messages.length) {
        if (timer.current) window.clearInterval(timer.current);
        timer.current = null;
        setPlaying(false);
      }
    }, 700);
  }

  async function play() {
    if (!room) return;
    setError("");
    let target = room.id;
    let response = await fetch(`/backend/api/pool/rooms/${target}/demo`, { method: "POST" });
    if (response.status === 404) {
      const created = await api<Room>("/api/pool/rooms", { method: "POST", body: "{}" });
      target = created.id;
      response = await fetch(`/backend/api/pool/rooms/${target}/demo`, { method: "POST" });
    }
    if (!response.ok) {
      setError(await response.text());
      return;
    }
    reveal((await response.json()) as Room);
  }

  async function send(event: FormEvent) {
    event.preventDefault();
    if (!room || text.length < 1) return;
    setError("");
    try {
      const next = await api<Room>(`/api/pool/rooms/${room.id}/messages`, {
        method: "POST",
        body: JSON.stringify({ memberId: speaker, text }),
      });
      if (timer.current) window.clearInterval(timer.current);
      timer.current = null;
      setPlaying(false);
      setRoom(next);
      setShown(next.messages.length);
      setText("");
      setConfirmNote("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Send failed");
    }
  }

  const visible = room?.messages.slice(0, shown) ?? [];
  const showCards = Boolean(shown >= 4 && room?.order);
  const nameOf = (id: string) => room?.members.find((member) => member.id === id)?.name ?? id;

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-orange-deep">{room?.badge ?? "Simulated Swiggy data"}</p>
          <h1 className="font-display text-3xl font-extrabold">{room?.hostelLabel ?? "Hostel C · Mango Yard"}</h1>
        </div>
        <button
          type="button"
          data-testid="play-hostel-chat"
          onClick={play}
          disabled={!room || playing}
          className="rounded-2xl bg-orange-deep px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-60"
        >
          Play hostel chat
        </button>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-card border border-line bg-paper p-4 shadow-card">
          <h2 className="font-display text-xl font-bold">Hostel chat</h2>
          <ol className="mt-4 space-y-3" data-testid="thread">
            {visible.map((message) => (
              <li key={`${message.memberId}-${message.text}`}>
                <p className="text-sm font-semibold">{nameOf(message.memberId)}</p>
                <p className="mt-1 rounded-card border border-line bg-mist px-3 py-2">{message.text}</p>
                <p className="mt-1 rounded-card bg-orange-soft px-3 py-2 text-sm">
                  <span className="font-semibold">Poolie. </span>
                  {message.poolieText}
                </p>
              </li>
            ))}
          </ol>
          <form onSubmit={send} className="mt-4 space-y-3">
            <div className="flex flex-wrap gap-2">
              {(room?.members ?? []).map((member) => (
                <button
                  key={member.id}
                  type="button"
                  onClick={() => setSpeaker(member.id)}
                  className={`rounded-full px-3 py-1.5 text-sm font-semibold ${
                    speaker === member.id ? "bg-orange-soft text-orange-deep" : "bg-mist text-ink-soft"
                  }`}
                >
                  {member.name}
                </button>
              ))}
            </div>
            <label className="block text-sm font-semibold" htmlFor="line">
              Speak as {nameOf(speaker)}
            </label>
            <textarea
              id="line"
              value={text}
              maxLength={500}
              onChange={(event) => setText(event.target.value)}
              className="min-h-24 w-full rounded-2xl border border-line bg-paper px-3 py-2"
            />
            <button type="submit" className="rounded-2xl bg-orange-deep px-4 py-2 text-sm font-semibold text-white">
              Send
            </button>
            <ul className="space-y-1 text-sm text-ink-soft">
              {LINES.map((line) => (
                <li key={line.id}>
                  <button
                    type="button"
                    className="text-left underline decoration-line"
                    onClick={() => {
                      setSpeaker(line.id);
                      setText(line.text);
                    }}
                  >
                    {nameOf(line.id)}: {line.text}
                  </button>
                </li>
              ))}
            </ul>
          </form>
          {error ? <p className="mt-3 text-sm text-meat">{error}</p> : null}
        </section>

        <div className="space-y-4">
          {showCards && room?.order ? (
            <article data-testid="order-card" className="rounded-card border border-line bg-paper p-4 shadow-card">
              <p className="text-sm font-semibold">{room.order.poweredBy}</p>
              <h2 className="font-display text-2xl font-bold">{room.order.restaurantName}</h2>
              <ul className="mt-3 divide-y divide-line">
                {room.order.lines.map((line) => (
                  <li key={line.memberId} className="flex items-baseline justify-between gap-3 py-2">
                    <span>
                      <span className="font-semibold">{nameOf(line.memberId)}</span>
                      <span className="mx-1 text-ink-soft">·</span>
                      {line.name}
                      <span className={`ml-2 text-sm font-semibold ${dietClass(line.dietLabel)}`}>{line.dietLabel}</span>
                      {line.note ? <span className="ml-2 text-sm text-ink-soft">{line.note}</span> : null}
                    </span>
                    <span className="num font-semibold">{rupee(line.priceRupees)}</span>
                  </li>
                ))}
              </ul>
              <dl className="mt-2 space-y-1 text-sm">
                <div className="flex justify-between">
                  <dt>Item total</dt>
                  <dd className="num">{rupee(room.order.itemTotalRupees)}</dd>
                </div>
                <div className="flex justify-between">
                  <dt>Coupon {room.order.couponCode ?? ""}</dt>
                  <dd className="num">−{rupee(room.order.discountRupees)}</dd>
                </div>
                {room.order.couponNote ? <p>{room.order.couponNote}</p> : null}
                <div className="flex justify-between">
                  <dt>Delivery{room.order.feesAreEstimates ? " (estimate)" : ""}</dt>
                  <dd className="num">{rupee(room.order.deliveryRupees)}</dd>
                </div>
                <div className="flex justify-between">
                  <dt>Packaging (estimate)</dt>
                  <dd className="num">{rupee(room.order.packagingRupees)}</dd>
                </div>
                <div className="flex justify-between">
                  <dt>Platform fee (estimate)</dt>
                  <dd className="num">{rupee(room.order.platformFeeRupees)}</dd>
                </div>
                <div className="flex justify-between text-base font-bold">
                  <dt>Grand total</dt>
                  <dd className="num">{rupee(room.order.grandTotalRupees)}</dd>
                </div>
              </dl>
              <h3 className="mt-4 font-display text-lg font-bold">Who pays</h3>
              <ul className="mt-2 space-y-1">
                {room.order.dues.map((due) => (
                  <li key={due.memberId} className="flex justify-between text-sm">
                    <span>
                      {nameOf(due.memberId)} · dish {rupee(due.itemRupees)} + shared {rupee(due.sharedRupees)}
                    </span>
                    <span className="num font-semibold">{rupee(due.dueRupees)}</span>
                  </li>
                ))}
              </ul>
              <p data-testid="settlement" className="mt-3 text-sm">
                {room.order.settlementText}
              </p>
              <button
                type="button"
                data-testid="confirm-swiggy"
                className="mt-4 rounded-2xl bg-orange-deep px-4 py-2 text-sm font-semibold text-white"
                onClick={() => setConfirmNote("No order was placed. The Swiggy cart was not changed.")}
              >
                Confirm in Swiggy app
              </button>
              {confirmNote ? (
                <p data-testid="confirm-note" className="mt-2 text-sm font-semibold">
                  {confirmNote}
                </p>
              ) : null}
            </article>
          ) : (
            <article className="rounded-card border border-dashed border-line bg-paper p-4 text-ink-soft">
              The order card appears after the fourth message.
            </article>
          )}

          {showCards && room?.dineout ? (
            <article data-testid="dineout-card" className="rounded-card border border-line bg-paper p-4 shadow-card">
              <p className="text-sm font-semibold">{room.dineout.poweredBy}</p>
              <h2 className="font-display text-2xl font-bold">{room.dineout.name}</h2>
              <p className="mt-1 num">{rupee(room.dineout.perHeadRupees)} a head</p>
              <p className="mt-2 font-semibold">
                {room.dineout.selectedTime}
                {room.dineout.isFree ? " · free" : ""} · {room.dineout.dealTitle}
              </p>
              <p className="text-sm text-ink-soft">Shown, not booked.</p>
              {room.dineout.otherTimes.length > 0 ? (
                <p className="mt-1 text-sm text-ink-soft">Other times: {room.dineout.otherTimes.join(", ")}</p>
              ) : null}
            </article>
          ) : null}
        </div>
      </div>
    </main>
  );
}
