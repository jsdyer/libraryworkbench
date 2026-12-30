export function printPlan(minutes, grams) {
  const time = Number(minutes);
  const material = Number(grams);
  if (!Number.isInteger(time) || time <= 0 || !Number.isFinite(material) || material <= 0) return null;
  const richmondHours = Math.ceil(time / 60);
  return {
    halifax: time < 120,
    richmond: time <= 480 ? 'Ultimaker 2+ / 2+ Connect or S7' : time <= 960 ? 'Ultimaker S7 only' : '',
    oakvilleRegular: time <= 180,
    oakvilleCost: material * 0.10,
    torontoRegular: time < 120,
    torontoCost: Math.max(0.15, material * 0.15),
    material: material * 0.10,
    richmondHours,
    richmondBand: time <= 960 ? {
      start: (richmondHours - 1) * 60 + 1,
      end: richmondHours * 60,
      cut: richmondHours > 1 ? time - (richmondHours - 1) * 60 : null,
    } : null,
    cost: 2 + material * 0.10 + richmondHours,
  };
}
