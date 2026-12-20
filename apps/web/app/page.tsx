import Link from "next/link";

export default function HomePage() {
  return (
    <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-16">
      <h1 className="font-display text-5xl font-extrabold tracking-tight text-orange sm:text-6xl">Campus Pool</h1>
      <p className="mt-4 max-w-2xl text-lg text-ink-soft">
        Four roommates, one restaurant, one delivery fee, and a split you can read out loud. Hostel Demand Radar
        shows when those orders bunch up.
      </p>
      <div className="mt-8 flex flex-col gap-3 sm:flex-row">
        <Link
          href="/pool"
          className="rounded-2xl bg-orange-deep px-5 py-3 text-center text-base font-semibold text-white shadow-card"
        >
          Hostel chat
        </Link>
        <Link
          href="/radar"
          className="rounded-2xl border border-line bg-paper px-5 py-3 text-center text-base font-semibold"
        >
          Demand radar
        </Link>
      </div>
      <div className="mt-12 grid gap-4 md:grid-cols-3">
        <article className="rounded-card border border-line bg-paper p-5 shadow-card">
          <h2 className="font-display text-2xl font-bold">One restaurant</h2>
          <p className="mt-2 text-ink-soft">
            Veg, egg, and non-veg stay intact. Poolie only keeps a place that is open and inside the crew&apos;s budgets.
          </p>
        </article>
        <article className="rounded-card border border-line bg-orange-soft p-5">
          <h2 className="font-display text-2xl font-bold">One shadow cart</h2>
          <p className="mt-2 text-ink-soft">
            Dishes stay with whoever ordered them. Delivery, packaging, and the platform fee are split equally, after the coupon.
          </p>
          <p className="mt-3 text-sm font-semibold">Powered by Swiggy</p>
        </article>
        <article className="rounded-card border border-line bg-paper p-5 shadow-card">
          <h2 className="font-display text-2xl font-bold">Or go out</h2>
          <p className="mt-2 text-ink-soft">
            A Dineout table sits next to the delivery split. The prototype stops before any booking or payment.
          </p>
          <p className="mt-3 text-sm font-semibold">Powered by Dineout</p>
        </article>
      </div>
      <p className="mt-8 max-w-2xl text-sm text-ink-soft">
        Mock mode is the default and is labelled Simulated Swiggy data. Lookups are read-only. Nothing here places an order.
      </p>
    </main>
  );
}
