// One object for both domains. Reserve before inference, including failed calls.
export function reserve(sql, visitor, now) {
  const day = 86400;
  sql.exec("CREATE TABLE IF NOT EXISTS reviews (visitor TEXT, ts INTEGER)");
  sql.exec("DELETE FROM reviews WHERE ts <= ?", now - day);
  const times = [...sql.exec("SELECT * FROM reviews ORDER BY ts")];
  const mine = times.filter((row) => row.visitor === visitor);
  const minute = times.filter((row) => row.ts > now - 60);
  const wait = Math.max(
    mine.length ? mine.at(-1).ts + 20 - now : 0,
    mine.length >= 10 ? mine[0].ts + day - now : 0,
    minute.length >= 8 ? minute[0].ts + 60 - now : 0,
    times.length >= 100 ? times[0].ts + day - now : 0,
  );
  if (wait > 0) return wait;
  sql.exec("INSERT INTO reviews VALUES (?, ?)", visitor, now);
  return 0;
}

export class ReviewQuota {
  constructor(ctx) {
    this.storage = ctx.storage;
  }
  async fetch(request) {
    const visitor = await request.text();
    const now = Math.floor(Date.now() / 1000);
    return Response.json(this.storage.transactionSync(() => reserve(this.storage.sql, visitor, now)));
  }
}
