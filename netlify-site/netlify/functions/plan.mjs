// POST /.netlify/functions/plan  { household, draft, today }  ->  { headline, items, unaware }
// The prompt is built here, not in the browser, so the endpoint can't be used as a general Claude proxy.
// Needs the ANTHROPIC_API_KEY environment variable set in Netlify (Site settings -> Environment variables).
import Anthropic from "@anthropic-ai/sdk";

const SERVICES = ["AC service", "Geyser check", "RO purifier service", "Full home deep cleaning", "Bathroom cleaning",
  "Kitchen cleaning", "Sofa & carpet cleaning", "Cockroach & ant pest control", "Salon at home (women)",
  "Haircut at home (men)", "Massage at home", "Electrician / plumber check"];

const SCHEMA = {
  type: "object",
  properties: {
    headline: { type: "string" },
    items: { type: "array", items: { type: "object", properties: {
      service: { type: "string", enum: SERVICES }, day: { type: "integer" }, why: { type: "string" }, tip: { type: "string" } },
      required: ["service", "day", "why", "tip"], additionalProperties: false } },
    unaware: { type: "array", items: { type: "object", properties: {
      service: { type: "string", enum: SERVICES }, why: { type: "string" } }, required: ["service", "why"], additionalProperties: false } },
  },
  required: ["headline", "items", "unaware"],
  additionalProperties: false,
};

const client = new Anthropic(); // reads ANTHROPIC_API_KEY
const str = (v, n) => String(v ?? "").slice(0, n);

export default async (req) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  let body;
  try { body = await req.json(); } catch { return Response.json({ error: "bad_json" }, { status: 400 }); }
  const h = body.household || {};
  const household = { firstService: str(h.firstName, 40), firstDate: str(h.date, 10), city: str(h.city, 20), home: str(h.home, 20),
    acUnits: Math.min(10, Math.max(0, +h.ac || 0)), livesThere: str(h.who, 20), pets: !!h.pets, roPurifier: !!h.purifier, electricGeyser: !!h.geyser, extra: str(h.extra, 300) };
  const draft = Array.isArray(body.draft) ? body.draft.slice(0, 6).map(d => ({ service: str(d.service, 40), day: +d.day || 0 })) : [];

  const prompt = `You help an Indian household plan at-home services (salon, cleaning, appliance care, pest control, repairs) after their FIRST booking on a home-services app, so the right next service happens at the right time.
Household: ${JSON.stringify(household)}
Today: ${str(body.today, 10)}. Day 0 = ${str(body.base, 10)} (their first booking, or today if that booking was long ago). Nothing may be due in the past.
A rule-based draft (typical service gaps; improve it, don't just copy it): ${JSON.stringify(draft)}
Rules: pick 3-4 items due between day 7 and day 110, most useful first by date; ground each "why" in THIS household's details, season and city (max 22 words, plain English, no hype); add a practical "tip" (max 12 words) for getting ready; never mention prices, discounts, offers or coupons; use realistic typical gaps; if "extra" mentions an event, plan around it. Also list 2-3 "unaware" services this home likely needs but people often don't know an app offers, each with a short why (max 12 words). Headline max 9 words.`;

  try {
    const resp = await client.beta.messages.create({
      model: "claude-opus-5-5",
      max_tokens: 4000,
      messages: [{ role: "user", content: prompt }],
      output_config: { effort: "low", format: { type: "json_schema", schema: SCHEMA } },
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
    });
    if (resp.stop_reason === "refusal" || resp.stop_reason === "max_tokens") return Response.json({ error: resp.stop_reason }, { status: 502 });
    const text = resp.content.find(b => b.type === "text")?.text;
    return Response.json(JSON.parse(text));
  } catch (e) {
    if (e instanceof Anthropic.RateLimitError) return Response.json({ error: "rate_limited" }, { status: 429 });
    if (e instanceof Anthropic.APIError) return Response.json({ error: "api_error", status: e.status }, { status: 502 });
    return Response.json({ error: "server_error" }, { status: 500 });
  }
};
