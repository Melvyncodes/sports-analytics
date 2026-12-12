export function summarize(made, attempted) {
  if (!Number.isSafeInteger(made) || !Number.isSafeInteger(attempted) ||
      attempted < 1 || made < 0 || made > attempted || attempted > 10000)
    throw new RangeError("Enter 1–10,000 attempts and makes between zero and attempts.");
  const rate = made / attempted;
  const z = 1.96;
  const divisor = 1 + z ** 2 / attempted;
  const center = (rate + z ** 2 / (2 * attempted)) / divisor;
  const margin = z * Math.sqrt(rate * (1-rate) / attempted +
    z ** 2 / (4 * attempted ** 2)) / divisor;
  return { rate, pointsPerShot: 2 * rate,
    low: Math.max(0, center-margin), high: Math.min(1, center+margin) };
}

