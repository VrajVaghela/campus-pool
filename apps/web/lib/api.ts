export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/backend${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export function rupee(value: number): string {
  const rounded = Number.isInteger(value) ? value.toString() : value.toFixed(2);
  return `₹${rounded}`;
}

export function slotLabel(slot: string): string {
  return slot.replace("_", " ");
}
