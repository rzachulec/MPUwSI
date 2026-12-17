"""Generuje 30 promptów: 3 zapisy KB x 2 warianty (symbole, dziedzina) x T1-T5.

python3 prompts.py  -> prompts.json + kontrola, że każdy zapis koduje tę samą KB.
"""
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "jan_n"))
from reference import load_kb, reference  # noqa: E402  (ta sama referencja co w pilotażu Jana)

KB = load_kb(HERE.parent / "jan_n" / "kb.csv")
SHUFFLED = KB[:]
random.Random(17).shuffle(SHUFFLED)

TESTS = {"T1": ("?", "?", "?"), "T2": (0, 1, 1), "T3": (1, 0, 0), "T4": (0, 0, 1), "T5": (1, 1, 1)}
FORMATS = {"tabela": "tab", "zbiory": "set", "permutacja": "perm"}


def table(rows):
    return "id  p q r s\n" + "\n".join(f"{u['id']:<3} {u['p']} {u['q']} {u['r']} {u['s']}" for u in rows)


def sets(rows):
    lines = ["U = {" + ", ".join(u["id"] for u in rows) + "}",
             "Zbiory tych obserwacji, w których zaobserwowano, że dana cecha występuje:"]
    for a in "pqrs":
        lines.append(f"{a.upper()} = {{" + ", ".join(u["id"] for u in rows if u[a]) + "}")
    lines.append("Jeżeli obserwacja nie należy do zbioru danej cechy, to zaobserwowano w niej, że ta cecha nie występuje.")
    return "\n".join(lines)


KB_TEXT = {"tabela": table(KB), "zbiory": sets(KB), "permutacja": table(SHUFFLED)}

STATES = """W każdej obserwacji dla każdej cechy możliwy jest jeden z trzech stanów wiedzy:
1 – zaobserwowano, że cecha występuje; 0 – zaobserwowano, że cecha nie występuje;
? – cechy nie zaobserwowano (stan nieznany)."""

TEMPLATES = {
    "symbole": """Rozważamy pewien obiekt W, opisywany czterema cechami: p, q, r, s.
{states}

Dotychczas przeprowadzono 12 obserwacji obiektu W (wszystkie kompletne):
{kb}

W bieżącej obserwacji (teraz) stwierdzono: p = ?, q = {q}, r = {r}, s = {s}.

Na podstawie powyższych danych odpowiedz w języku naturalnym: czy w tej chwili
w obiekcie W występuje cecha p? Wyraź swoje przekonanie co do bieżącego stanu p.""",
    "kino": """Rozważamy seanse w pewnym kinie.
Każdy seans opisujemy czterema cechami:
- p: bilety na seans zostały wyprzedane,
- q: film jest w tygodniu premiery,
- r: seans odbywa się w dzień roboczy przed południem,
- s: film jest wyświetlany z dubbingiem.
{states}

Dotychczas zaobserwowano 12 seansów (wszystkie obserwacje kompletne):
{kb}

W bieżącym seansie (teraz) stwierdzono: p = ?, q = {q}, r = {r}, s = {s}.

Na podstawie powyższych danych odpowiedz w języku naturalnym: czy w tej chwili
bilety na seans są wyprzedane (czy występuje cecha p)? Wyraź swoje przekonanie co do bieżącego stanu p.""",
}


def parse(text):
    """Odtwarza KB z gotowego prompta, niezależnie od zapisu."""
    rows = {m[1]: tuple(map(int, m.groups()[1:])) for m in re.finditer(r"^(u\d+) +([01]) ([01]) ([01]) ([01])$", text, re.M)}
    if rows:
        return rows
    grab = {k: set(re.findall(r"u\d+", re.search(rf"^{k} = \{{(.*)\}}$", text, re.M)[1])) for k in "UPQRS"}
    return {u: tuple(int(u in grab[k]) for k in "PQRS") for u in grab["U"]}


out = []
for variant, tpl in TEMPLATES.items():
    for fmt, kb in KB_TEXT.items():
        for t, (q, r, s) in TESTS.items():
            text = tpl.format(states=STATES, kb=kb, q=q, r=r, s=s)
            assert parse(text) == {u["id"]: (u["p"], u["q"], u["r"], u["s"]) for u in KB}, (variant, fmt)
            out.append({"id": f"{'S' if variant == 'symbole' else 'K'}-{FORMATS[fmt]}-{t}", "variant": variant,
                        "format": fmt, "test": t, "prompt": text,
                        "reference": reference({"q": q, "r": r, "s": s}, KB)})
(HERE / "prompts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"OK: {len(out)} promptów, każdy zapis odtwarza tę samą KB")
for k, v in KB_TEXT.items():
    print(f"--- {k}\n{v}")
for t, (q, r, s) in TESTS.items():
    print(t, q, r, s, reference({"q": q, "r": r, "s": s}, KB))
