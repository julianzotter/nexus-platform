"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { handler } = require("../handler.js").runtime;
const manifest = require("../plugin.json");
const fakeKey = "fixture-only";
const input = { ticker_symbols: " aapl, MSFT, aapl " };
const row = { symbol: "AAPL", date: "2025-01-02T00:00:00+0000", exchange: "XNAS", close: 10, price_currency: "usd" };

async function invoke(t, args, reply, key = fakeKey) {
  const calls = [];
  const original = global.fetch;
  global.fetch = async (url, opts) => {
    calls.push({ url, opts });
    return reply();
  };
  t.after(() => { global.fetch = original; });
  const result = await handler.call({ runtimeArgs: { MARKETSTACK_API_KEY: key } }, args);
  assert.equal(typeof result, "string");
  assert.ok(!result.includes(fakeKey));
  return { data: JSON.parse(result), calls };
}
const success = body => () => ({ ok: true, json: async () => body });

test("latest batch uses HTTPS, strips duplicates, preserves exchange and currency", async t => {
  const { data, calls } = await invoke(t, input, success({ data: [row, { ...row, symbol: "MSFT" }] }));
  assert.equal(data.status, "ok");
  assert.deepEqual(data.quotes[0], { symbol: "AAPL", date: "2025-01-02", close: 10, exchange: "XNAS", currency: "usd" });
  assert.equal(calls.length, 1);
  const { url, opts } = calls[0];
  assert.equal(url.origin + url.pathname, "https://api.marketstack.com/v2/eod/latest");
  assert.equal(url.searchParams.get("symbols"), "AAPL,MSFT");
  assert.equal(url.searchParams.get("access_key"), fakeKey);
  assert.equal(opts.redirect, "error");
});
test("exact date bounds and no substitution for a missing price", async t => {
  const args = { ...input, trading_date: "2025-01-02" };
  const { data, calls } = await invoke(t, args, success({ data: [row, { ...row, symbol: "MSFT", date: "2025-01-01" }] }));
  assert.equal(calls[0].url.pathname, "/v2/eod");
  for (const p of ["date_from", "date_to"]) assert.equal(calls[0].url.searchParams.get(p), args.trading_date);
  assert.equal(data.status, "partial");
  assert.deepEqual(data.missing, ["MSFT"]);
});
test("null close, wrong ticker, and bad date never become prices", async t => {
  const { data } = await invoke(t, input, success({ data: [{ ...row, close: null }, { ...row, symbol: "OTHER" }, { ...row, date: "2025-02-31" }] }));
  assert.equal(data.status, "no_data");
  assert.deepEqual(data.missing, ["AAPL", "MSFT"]);
});
test("no key means zero requests", async t => {
  const { data, calls } = await invoke(t, input, null, "");
  assert.equal(data.code, "setup");
  assert.equal(calls.length, 0);
});
for (const [label, args, code] of [
  ["empty ticker", { ticker_symbols: "" }, "symbols"],
  ["query separators", { ticker_symbols: "AAPL&access_key=2" }, "symbols"],
  ["over limit", { ticker_symbols: Array.from({length: 101}, (_, i) => "T" + i).join(",") }, "symbols"],
  ["invalid date", { ...input, trading_date: "2025-02-29" }, "date"]
]) test(label, async t => {
  const { data, calls } = await invoke(t, args, null);
  assert.equal(data.code, code);
  assert.equal(calls.length, 0);
});
for (const status of [401, 403, 429, 503]) test("HTTP " + status, async t => {
  const { data } = await invoke(t, input, () => ({ ok: false, status }));
  assert.equal(data.code, "http_" + status);
});
for (const [label, response, code] of [
  ["provider error", success({ error: { message: fakeKey } }), "response"],
  ["invalid payload", success({ data: null }), "response"],
  ["truncated page", success({ pagination: { total: 2 }, data: [row] }), "truncated"],
  ["unreadable JSON", () => ({ ok: true, json() { throw new Error(fakeKey); } }), "upstream"],
  ["timeout", () => { throw Object.assign(new Error(fakeKey), { name: "TimeoutError" }); }, "timeout"]
]) test(label, async t => {
  const { data } = await invoke(t, input, response);
  assert.equal(data.code, code);
});
test("manifest examples match exposed arguments", () => {
  for (const example of manifest.examples) {
    const call = JSON.parse(example.call);
    assert.ok(call.ticker_symbols || call.topic);
    assert.ok(Object.keys(call).every(k => Object.hasOwn(manifest.entrypoint.params, k)));
  }
});

test("every documented topic works offline without credentials", async t => {
  const { data: index } = await invoke(t, { topic: "index" }, null, "");
  const ids = Object.keys(index.topics);
  assert.equal(ids.length, 17);
  for (const topic of ids) {
    const { data, calls } = await invoke(t, { topic }, null, "");
    assert.equal(data.status, "ok");
    assert.ok(data.steps && data.platform && data.data_flow);
    assert.ok(data.sources.every(url => new URL(url).protocol === "https:"));
    assert.equal(calls.length, 0);
  }
});
test("empty request opens the local tool index", async t => {
  const { data, calls } = await invoke(t, {}, null, "");
  assert.ok(data.topics.meeting);
  assert.equal(calls.length, 0);
});
test("unknown topic and mixed modes cannot trigger an external request", async t => {
  for (const [args, code] of [[{ topic: "constructor" }, "topic"], [{ topic: "meeting", ...input }, "mode"]]) {
    const { data, calls } = await invoke(t, args, null);
    assert.equal(data.code, code);
    assert.equal(calls.length, 0);
  }
});
