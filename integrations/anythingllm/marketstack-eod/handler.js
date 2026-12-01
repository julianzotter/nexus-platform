"use strict";

const topics = require("./werkzeuge.js");

const error = (code, message) => JSON.stringify({ status: "error", code, message });

function validDay(day) {
  if (typeof day !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
  const time = Date.parse(day + "T00:00:00Z");
  return Number.isFinite(time) && new Date(time).toISOString().slice(0, 10) === day;
}

function quoteResult(rows, symbols, day) {
  const quotes = [];
  for (const row of rows) {
    if (!row || !symbols.includes(row.symbol) || !Number.isFinite(row.close)) continue;
    const date = typeof row.date === "string" ? row.date.split("T")[0] : "";
    if (!validDay(date) || (day && date !== day)) continue;
    quotes.push({
      symbol: row.symbol, date, close: row.close,
      exchange: row.exchange || null, currency: row.price_currency || null
    });
  }
  const missing = symbols.filter(symbol => !quotes.some(q => q.symbol === symbol));
  const status = !quotes.length ? "no_data" : missing.length ? "partial" : "ok";
  return JSON.stringify({ status, source: "Marketstack", trading_date: day || "latest", quotes, missing });
}

module.exports.runtime = {
  handler: async function (args) {
    if (args?.topic || (!args?.ticker_symbols && args?.ticker_symbols !== "" && !args?.trading_date)) {
      if (args?.ticker_symbols || args?.trading_date) return error("mode", "Werkzeugauskunft und Kursabfrage einzeln aufrufen.");
      const topic = String(args?.topic || "index").trim().toLowerCase();
      if (topic === "index") {
        const index = Object.fromEntries(Object.entries(topics).map(([id, entry]) => [id, entry.title]));
        return JSON.stringify({ status: "ok", topics: index });
      }
      if (!Object.hasOwn(topics, topic)) return error("topic", "Unbekanntes Thema. Mit topic=index die verfügbaren Themen abrufen.");
      return JSON.stringify({ status: "ok", topic, ...topics[topic] });
    }
    const input = args?.ticker_symbols;
    if (typeof input !== "string") return error("symbols", "Ticker als Text angeben.");
    const symbols = [...new Set(input.split(",").map(s => s.trim().toUpperCase()))];
    if (symbols.length > 100 || symbols.some(s => !/^[A-Z0-9][A-Z0-9.-]{0,31}$/.test(s))) {
      return error("symbols", "1 bis 100 gültige Ticker mit Komma trennen.");
    }
    const day = args.trading_date ?? "";
    if (day !== "" && !validDay(day)) return error("date", "Gültigen Kalendertag als YYYY-MM-DD angeben.");
    const key = this.runtimeArgs?.MARKETSTACK_API_KEY?.trim();
    if (!key) return error("setup", "API-Schlüssel in den Skill-Einstellungen eintragen.");
    const url = new URL(day ? "https://api.marketstack.com/v2/eod" : "https://api.marketstack.com/v2/eod/latest");
    url.searchParams.set("symbols", symbols.join(","));
    url.searchParams.set("limit", "1000");
    if (day) {
      url.searchParams.set("date_from", day);
      url.searchParams.set("date_to", day);
    }
    url.searchParams.set("access_key", key);
    try {
      const response = await fetch(url, { redirect: "error", signal: AbortSignal.timeout(15000) });
      if (!response.ok) {
        const advice = { 401: "API-Schlüssel prüfen.", 403: "Tarif und Zugriff prüfen.", 429: "Kontingent oder Abrufrate prüfen." };
        return error("http_" + response.status, advice[response.status] || "Marketstack-Anfrage fehlgeschlagen.");
      }
      const body = await response.json();
      if (body?.error || !Array.isArray(body?.data)) return error("response", "Keine gültige Marketstack-Datenantwort.");
      if (body.pagination?.total > body.data.length) {
        return error("truncated", "Unvollständige Ergebnisse. Weniger Ticker pro Abfrage verwenden.");
      }
      return quoteResult(body.data, symbols, day);
    } catch (e) {
      if (e?.name === "TimeoutError" || e?.name === "AbortError") return error("timeout", "Zeitlimit für Marketstack erreicht.");
      return error("upstream", "Verbindung oder JSON-Antwort von Marketstack prüfen.");
    }
  }
};
