"use client";

import { useEffect, useMemo, useState } from "react";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, rupee, slotLabel } from "@/lib/api";
import type { BatchResult, Heatmap, RadarPayload, Series } from "@/lib/types";

const HOSTELS = [
  { id: "A", nickname: "Neem Court" },
  { id: "B", nickname: "River Block" },
  { id: "C", nickname: "Mango Yard" },
  { id: "D", nickname: "Cedar Wing" },
  { id: "E", nickname: "Lotus Court" },
  { id: "F", nickname: "Palm House" },
  { id: "G", nickname: "Jasmine House" },
  { id: "H", nickname: "Banyan Block" },
  { id: "I", nickname: "Coral Wing" },
];

const SLOTS = ["breakfast", "lunch", "snacks", "dinner", "late_night"];

const EVENTS = [
  { key: "examLateNight" as const, label: "Exam week, late night" },
  { key: "fest" as const, label: "Fest days, all slots" },
  { key: "messClosed" as const, label: "Mess closed, all slots" },
];

function heatColor(value: number, max: number): string {
  if (max <= 0) return "#F6F3EF";
  const t = value / max;
  if (t > 0.66) return "#FF5200";
  if (t > 0.33) return "#FFF1E8";
  return "#F6F3EF";
}

export function RadarApp() {
  const [radar, setRadar] = useState<RadarPayload | null>(null);
  const [heatmap, setHeatmap] = useState<Heatmap | null>(null);
  const [series, setSeries] = useState<Series | null>(null);
  const [incentive, setIncentive] = useState(0);
  const [batch, setBatch] = useState<BatchResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancel = false;
    Promise.all([
      api<RadarPayload>("/api/radar"),
      api<Heatmap>("/api/radar/heatmap"),
      api<Series>("/api/radar/series"),
    ])
      .then(([nextRadar, nextHeat, nextSeries]) => {
        if (cancel) return;
        setRadar(nextRadar);
        setHeatmap(nextHeat);
        setSeries(nextSeries);
      })
      .catch((err: Error) => {
        if (!cancel) setError(err.message);
      });
    return () => {
      cancel = true;
    };
  }, []);

  useEffect(() => {
    if (!radar) return;
    let cancel = false;
    api<BatchResult>("/api/radar/batching", {
      method: "POST",
      body: JSON.stringify({ orders: radar.selectedOrders, incentive }),
    })
      .then((next) => {
        if (!cancel) setBatch(next);
      })
      .catch((err: Error) => {
        if (!cancel) setError(err.message);
      });
    return () => {
      cancel = true;
    };
  }, [radar, incentive]);

  const maxOrders = useMemo(() => {
    const values = heatmap?.cells.map((cell) => cell.orders) ?? [1];
    return Math.max(1, ...values);
  }, [heatmap]);

  const days = useMemo(() => {
    const grouped = new Map<string, { slot: string; orders: number }[]>();
    for (const row of radar?.next7Days ?? []) {
      const list = grouped.get(row.date) ?? [];
      list.push({ slot: row.slot, orders: row.orders });
      grouped.set(row.date, list);
    }
    return [...grouped.entries()];
  }, [radar]);

  const cell = (hostelId: string, slot: string) =>
    heatmap?.cells.find((item) => item.hostelId === hostelId && item.slot === slot);

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <p className="text-sm font-semibold text-orange-deep">{radar?.dataLabel ?? "Simulated data"}</p>
      <h1 className="font-display text-3xl font-extrabold">Hostel Demand Radar</h1>
      <p className="mt-2 max-w-3xl text-sm text-ink-soft" data-testid="radar-footnote">
        {radar?.footnote}
      </p>
      {error ? <p className="mt-3 text-sm text-meat">{error}</p> : null}

      <section className="mt-6 overflow-x-auto rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">One-step error, last 28 days</h2>
        <table className="mt-3 w-full min-w-[520px] text-left text-sm">
          <thead>
            <tr className="text-ink-soft">
              <th className="py-2 font-semibold">Method</th>
              <th className="py-2 font-semibold">MAE</th>
              <th className="py-2 font-semibold">WAPE</th>
              <th className="py-2 font-semibold">Peak-slot recall</th>
            </tr>
          </thead>
          <tbody>
            {(radar?.metrics ?? []).map((row) => (
              <tr key={row.label} className="border-t border-line">
                <td className="py-2">{row.label}</td>
                <td className="num py-2">{row.mae.toFixed(3)}</td>
                <td className="num py-2">{row.wape.toFixed(3)}</td>
                <td className="num py-2">{row.peakSlotRecall.toFixed(3)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="mt-4 overflow-x-auto rounded-card border border-line bg-paper p-4 shadow-card" data-testid="heatmap">
        <h2 className="font-display text-xl font-bold">
          {heatmap?.weekday} {heatmap?.date} · one-step
        </h2>
        <p className="text-sm text-ink-soft">Hostel C late night is the selected cell.</p>
        <div className="mt-3 min-w-[640px]">
          <div className="grid grid-cols-[140px_repeat(5,minmax(0,1fr))] gap-1 text-xs font-semibold">
            <span />
            {SLOTS.map((slot) => (
              <span key={slot} className="px-1 capitalize text-ink-soft">
                {slotLabel(slot)}
              </span>
            ))}
            {HOSTELS.map((hostel) => (
              <div key={hostel.id} className="contents">
                <span className="self-center">
                  {hostel.id} · {hostel.nickname}
                </span>
                {SLOTS.map((slot) => {
                  const orders = cell(hostel.id, slot)?.orders ?? 0;
                  const selected = hostel.id === "C" && slot === "late_night";
                  return (
                    <span
                      key={slot}
                      className={`num rounded-xl px-2 py-3 text-center ${selected ? "ring-2 ring-ink" : ""}`}
                      style={{ background: heatColor(orders, maxOrders) }}
                    >
                      {orders}
                    </span>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mt-4 overflow-x-auto rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">Hostel C late night, one-step</h2>
        <div className="mt-3 h-72 min-w-[640px]">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={series?.points ?? []}>
              <CartesianGrid stroke="#E7E0D8" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} minTickGap={24} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="actual" name="Actual" stroke="#1C1917" dot={false} strokeWidth={2} />
              <Line type="monotone" dataKey="forecast" name="LightGBM" stroke="#FF5200" dot={false} strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="mt-4 rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">Event lifts on the simulated history</h2>
        <ul className="mt-3 space-y-3">
          {EVENTS.map((event) => {
            const lift = radar?.events[event.key] ?? 0;
            return (
              <li key={event.key}>
                <div className="flex justify-between text-sm">
                  <span>{event.label}</span>
                  <span className="num font-semibold">{lift >= 0 ? "+" : ""}{(lift * 100).toFixed(1)}%</span>
                </div>
                <div className="mt-1 h-2 rounded-full bg-mist">
                  <div className="h-2 rounded-full bg-orange" style={{ width: `${Math.min(100, Math.max(0, lift * 40))}%` }} />
                </div>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="mt-4 rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">Batching window</h2>
        <p data-testid="scenario-line" className="text-sm text-ink-soft">
          {radar?.scenarioLine ?? "This is a scenario, not a measured result."}
        </p>
        <label className="mt-3 block text-sm font-semibold" htmlFor="incentive">
          Incentive {rupee(incentive)} · {radar?.selectedOrders ?? 0} orders in the selected cell
        </label>
        <input
          id="incentive"
          data-testid="incentive"
          type="range"
          min={0}
          max={40}
          step={5}
          value={incentive}
          onChange={(event) => setIncentive(Number(event.target.value))}
          className="mt-2 w-full accent-orange"
        />
        {batch ? (
          <dl className="mt-3 grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
            <div>
              <dt className="text-ink-soft">Trips before</dt>
              <dd className="num text-lg font-bold">{batch.tripsBefore}</dd>
            </div>
            <div>
              <dt className="text-ink-soft">Trips after</dt>
              <dd className="num text-lg font-bold">{batch.tripsAfter}</dd>
            </div>
            <div>
              <dt className="text-ink-soft">Trips saved</dt>
              <dd className="num text-lg font-bold">{batch.tripsSaved}</dd>
            </div>
            <div>
              <dt className="text-ink-soft">Rupees avoided</dt>
              <dd className="num text-lg font-bold">{batch.savedPerStudent.toFixed(2)}</dd>
            </div>
          </dl>
        ) : null}
        <p className="mt-2 text-sm text-ink-soft">
          {batch?.unlocked ? "Free delivery is unlocked." : "The discount stays locked."} ETA {batch?.etaChangeMinutes ?? 0} min.
          Joiners {batch?.joiners ?? 0}.
        </p>
      </section>

      <section className="mt-4 overflow-x-auto rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">Next 7 days, Hostel C</h2>
        <div className="mt-3 flex min-w-[640px] gap-2">
          {days.map(([date, slots]) => (
            <article key={date} className="min-w-24 flex-1 rounded-2xl bg-mist p-2 text-xs">
              <p className="font-semibold">{date.slice(5)}</p>
              <ul className="mt-1 space-y-1">
                {slots.map((slot) => (
                  <li key={slot.slot} className="flex justify-between gap-2">
                    <span className="capitalize">{slotLabel(slot.slot)}</span>
                    <span className="num">{slot.orders}</span>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      <section className="mt-4 overflow-x-auto rounded-card border border-line bg-paper p-4 shadow-card">
        <h2 className="font-display text-xl font-bold">Campus Streaks</h2>
        <p data-testid="streak-intro" className="mt-1 max-w-3xl text-sm text-ink-soft">
          {radar?.streakIntro}
        </p>
        <table className="mt-3 w-full min-w-[640px] text-left text-sm">
          <thead>
            <tr className="text-ink-soft">
              <th className="py-2 font-semibold">Hostel</th>
              <th className="py-2 font-semibold">Late-night mean</th>
              <th className="py-2 font-semibold">Pooled</th>
              <th className="py-2 font-semibold">Target</th>
              <th className="py-2 font-semibold">Reward</th>
            </tr>
          </thead>
          <tbody>
            {(radar?.streaks ?? []).map((streak) => {
              const hostel = HOSTELS.find((item) => item.id === streak.hostelId);
              return (
                <tr key={streak.hostelId} className="border-t border-line">
                  <td className="py-2">
                    {streak.hostelId} · {hostel?.nickname}
                  </td>
                  <td className="num py-2">{streak.lateNightMean.toFixed(1)}</td>
                  <td className="num py-2">{streak.pooledOrders.toFixed(1)}</td>
                  <td className="num py-2">{streak.weeklyTarget}</td>
                  <td className="py-2">{streak.reward}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </section>
    </main>
  );
}
