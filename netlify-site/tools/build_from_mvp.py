"""Regenerate netlify-site/public/index.html from mvp/index.html (run from the repo root).
Swaps the in-Claude capabilities for: a Netlify function (Claude), a direct .ics download, and Netlify Forms (test log)."""
import re
from pathlib import Path
s = Path("mvp/index.html").read_text()
s = s.replace('let samplePromise = window.claude ? window.claude.use("sample") : Promise.resolve(null);\n', '')
s, n = re.subn(r'  const sample = await samplePromise;.*?const r = await sample\.json\(prompt, \{modelTier:"default"\}\);',
 '''  $("ai").disabled = true; $("status").textContent = "Thinking about your home...";
  try {
    const res = await fetch("/.netlify/functions/plan", {method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({household:h, draft:draft.items, base:draft.base, today:iso(today)})});
    if (!res.ok) throw {code: res.status === 429 ? "rate_limited" : "server"};
    const r = await res.json();''', s, flags=re.S); assert n == 1
s, n = re.subn(r'const dlPromise = .*?\n\};\n', '''$("ics").onclick = () => {
  if (!plan) return;
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([ics()], {type:"text/calendar"}));
  a.download = "home-care-reminders.ics"; document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  $("icsStatus").textContent = "Downloaded. Open the file to add the reminders to your calendar.";
};
''', s, flags=re.S); assert n == 1
s, n = re.subn(r'// Researcher test log \(db\).*?\n\};\n', '''// Researcher test log -> Netlify Forms (Site -> Forms -> test-session)
$("tList").textContent = "Saved sessions appear in Netlify under Forms -> test-session.";
$("tSave").onclick = async () => {
  const code = clean($("tCode").value, 12); if (!code) { $("tStatus").textContent = "Add a tester code first."; return; }
  const tasks = ["t1","t2","t3","t4"].map(t => $(t).checked);
  const rec = {"form-name":"test-session", code, segment:$("tSeg").value, tasks:tasks.map(b => b ? 1 : 0).join(""),
    tasksDone:String(tasks.filter(Boolean).length), intent:$("tIntent").value, minutes:$("tMins").value,
    notes:clean($("tNotes").value, 1000), plan: plan ? plan.by + ": " + plan.items.map(i=>i.service).join(", ") : ""};
  $("tSave").disabled = true;
  try { const r = await fetch("/", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:new URLSearchParams(rec).toString()});
    if (!r.ok) throw 0; $("tStatus").textContent = `Saved ${code}.`; }
  catch { $("tStatus").textContent = "Couldn't save. Note it by hand."; }
  finally { $("tSave").disabled = false; }
};
''', s, flags=re.S); assert n == 1
form = '<form name="test-session" data-netlify="true" hidden><input name="code"><input name="segment"><input name="tasks"><input name="tasksDone"><input name="intent"><input name="minutes"><textarea name="notes"></textarea><input name="plan"></form>\n'
s = s.replace('<script>\n{', form + '<script>\n{', 1)
style_end = s.index('</style>') + len('</style>')
html = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        + s[:style_end] + '\n</head><body>\n' + s[style_end:] + '\n</body></html>\n')
Path("netlify-site/public/index.html").write_text(html)
print("wrote netlify-site/public/index.html")
