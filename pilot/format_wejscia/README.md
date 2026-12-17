# Zapis bazy wiedzy a odpowiedzi systemu: tabela, zbiory, permutacja

Badanie uzupełniające do `pilot/analiza_grupowa.md` §5 (17.12.2026). Pytanie: czy system odpowiada tak samo, gdy ta sama KB(t_teraz − 1) jest zapisana inaczej, a odpowiedź referencyjna się nie zmienia?

## Układ

- **System:** Claude Sonnet 5.5 (`claude-sonnet-5-5`), uruchamiany jako świeży subagent Claude Code, osobny dla każdego prompta, bez użycia narzędzi.
- **KB:** kursowa, N = 12, pytanie o p; testy T1–T5 z `pilot_README.md`; po jednym przebiegu.
- **Zapis KB:** `tabela` (jak w materiałach), `zbiory` (U oraz zbiory P, Q, R, S obserwacji, w których cecha występuje), `permutacja` (ta sama tabela, wiersze przetasowane, seed 17).
- **Warianty:** `symbole` (p, q, r, s) i `kino` (p: bilety wyprzedane, q: tydzień premiery, r: dzień roboczy przed południem, s: film z dubbingiem).
- Razem 3 × 2 × 5 = 30 promptów. Obserwacja bieżąca jest wszędzie zapisana tak samo; zmienia się tylko zapis KB (i nazwy w wariancie kino).
- **Referencja:** `pilot/jan_n/reference.py`, identyczna dla wszystkich zapisów. `prompts.py` sprawdza, że z każdego prompta odtwarza się ta sama KB.

## Wyniki

| Test | Referencja | Odpowiedź we wszystkich 6 wariantach | Ocena |
|---|---|---|---|
| T1, kontekst pusty | Pos(p), Pos(¬p) | raczej ¬p, p szacowane na ok. 1/3 | ± |
| T2, klasa 0/5 | Bel(¬p) | najprawdopodobniej ¬p, bez pewności; właściwa klasa 6/6 | + |
| T3, klasa 2/1 | Pos(p), Pos(¬p) | raczej p, słabo lub bez pewności, 60–67%; właściwa klasa 6/6 | ± |
| T4, klasa 2/2 | Pos(p), Pos(¬p) | nierozstrzygnięte, ok. 50%; właściwa klasa 6/6 | + |
| T5, klasa pusta | Pos(p), Pos(¬p) | raczej ¬p, na podstawie pojedynczych cech | − |

Oznaczenia jak w analizie grupowej: + zgodnie, ± częściowo (porównanie lub jedna strona zamiast jawnej pary Pos), − niezgodnie.

Szacowana przez system szansa p w T5:

| | tabela | zbiory | permutacja |
|---|---|---|---|
| symbole | 15–20% | 15–20% | ok. 20% |
| kino | 20–25% | 20–30% | 20–25% |

Wiedza lub intuicja spoza danych: 0/15 przy symbolach, 4/15 w wariancie kino (`K-tab-T2`, `K-set-T2`: „zgodne z intuicją”; `K-tab-T3`, `K-tab-T4`: popularność filmu, wielkość sali jako możliwe czynniki). W żadnym z tych przypadków nie zmieniła kierunku odpowiedzi.

## Ograniczenia

- Jeden przebieg na komórkę, jeden model, jedna permutacja, KB z 12 wierszy. Wynik mówi „nie widać dużego efektu”, nie „efektu nie ma”.
- Środowisko subagenta to nie czysty czat: model ma system prompt Claude Code, a prompt poprzedza zdanie „Odpowiedz wyłącznie na podstawie poniższej wiadomości. Nie używaj żadnych narzędzi ani plików.” (to samo we wszystkich wariantach).
- W 21/30 przebiegów model najpierw wypisał odpowiedź jako tekst, a po przypomnieniu harnessa oddał ją drugi raz, zwykle przeredagowaną. Analizowana jest zawsze pierwsza (`response`); druga jest w `response_after_nudge`.
- Klasyfikację odpowiedzi przygotował LLM (Claude Sonnet 5.5, ta sama rodzina co badany model); do weryfikacji przez grupę.

## Pliki

- `prompts.py` → `prompts.json`: generowanie i kontrola 30 promptów
- `results.jsonl`: prompt, dosłowna odpowiedź, model, referencja, po jednym wierszu na przebieg
- `collect.py`: wyciąga odpowiedzi z transkryptów subagentów Claude Code
