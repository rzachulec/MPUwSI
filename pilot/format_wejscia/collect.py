"""Zbiera odpowiedzi subagentów z transkryptów Claude Code do results.jsonl.

python3 collect.py <katalog subagents/ sesji Claude Code>
Dopasowuje transkrypt do prompta po dokładnej treści; zapisuje model i liczbę wywołań narzędzi.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREFIX = "Odpowiedz wyłącznie na podstawie poniższej wiadomości. Nie używaj żadnych narzędzi ani plików.\n\n"
prompts = {p["prompt"]: p for p in json.loads((HERE / "prompts.json").read_text())}

rows, unmatched = {}, []
for f in sorted(Path(sys.argv[1]).glob("agent-*.jsonl"), key=lambda f: f.stat().st_mtime):
    ev = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    user = next((e for e in ev if e.get("type") == "user"), None)
    c = user["message"]["content"] if user else ""
    sent = c if isinstance(c, str) else "".join(b.get("text", "") for b in c)
    p = prompts.get(sent.removeprefix(PREFIX).strip()) if sent.startswith(PREFIX) else None
    if p is None:
        unmatched.append((f.name, sent[-160:]))
        continue
    text, tools, models, ts, handback = [], [], set(), None, None
    for e in ev:
        if e.get("type") != "assistant":
            continue
        models.add(e["message"].get("model"))
        ts = e.get("timestamp")
        for b in e["message"]["content"]:
            if b["type"] == "text":
                text.append(b["text"])
            elif b["type"] == "tool_use" and b["name"] == "SubagentHandback":
                handback = max((v for v in b["input"].values() if isinstance(v, str)), key=len)
            elif b["type"] == "tool_use":
                tools.append(b["name"])
    extra = {}
    # Czasem model najpierw wypisuje wywołanie jako tekst, a oddaje odpowiedź dopiero po przypomnieniu
    # harnessa (zwykle skróconą). Odpowiedzią na prompt jest ta pierwsza.
    first = next((m for t in text if (m := re.fullmatch(r'\s*SubagentHandback\(\{message: (".*")\}\)\s*', t, re.S))), None)
    if first:
        text = [json.loads(first[1])]
        extra = {"note": "pierwsza odpowiedź wypisana jako tekst; response_after_nudge = wersja oddana po przypomnieniu harnessa",
                 "response_after_nudge": handback}
    elif handback:
        text = [handback]
    if text:
        rows[p["id"]] = {**p, "wrapper": PREFIX.strip(), "model": sorted(m for m in models if m),
                         "tool_calls": tools, "timestamp": ts, "response": "\n".join(text), **extra}

with open(HERE / "results.jsonl", "w") as out:
    for p in prompts.values():
        if p["id"] in rows:
            out.write(json.dumps(rows[p["id"]], ensure_ascii=False) + "\n")
print(f"{len(rows)}/{len(prompts)} odpowiedzi")
for r in rows.values():
    print(r["id"], r["model"], "tools:", r["tool_calls"], len(r["response"]))
print("niedopasowane:", unmatched)
print("brakuje:", [p["id"] for p in prompts.values() if p["id"] not in rows])
