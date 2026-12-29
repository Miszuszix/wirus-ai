# Notatki robocze Claude'a

Pliki dla Claude'a, żeby nowa sesja albo sesja po streszczeniu kontekstu szybko weszła w temat.

**Źródłem prawdy jest [CLAUDE.md](../CLAUDE.md).** Jeśli coś tutaj się z nim nie zgadza, wygrywa CLAUDE.md, a błąd trzeba tu poprawić.

## Start sesji

1. Linie "Aktualny etap" i "Tryb" w CLAUDE.md. Bez sygnału startu od Adriana nie zaczynaj pracy.
2. [dziennik.md](dziennik.md), sekcja "Teraz".
3. `git status` i `git log --oneline -10`: czy nie została niedokończona zmiana.
4. `uv run pytest`: czy punkt wyjścia jest zdrowy.

## Pliki

| Plik | Kiedy czytać |
|---|---|
| [dziennik.md](dziennik.md) | zawsze na początku: gdzie jesteśmy, co dalej, pomiary |
| [tryb-samodzielny.md](tryb-samodzielny.md) | przed samodzielną pracą: pętla, samokontrola, cofanie, subagenci, treningi |
| [zasady-pracy.md](zasady-pracy.md) | przed zmianą w kodzie: polecenia, commity, pułapki środowiska |
| [decyzje.md](decyzje.md) | przed decyzją i po niej: co ustaliłem bez Adriana i dlaczego |
| [architektura.md](architektura.md) | przed dodaniem modułu: co gdzie leży i co od czego zależy |
| [silnik-przypadki.md](silnik-przypadki.md) | etap 2: zasady jako warunki i lista testów |
| [rl-notatki.md](rl-notatki.md) | etapy 4-7: pułapki uczenia i sprawy do zaprojektowania |
| [strategie.md](strategie.md) | jakie strategie odkrył bot 1 na 1, z liczbami i przykładami |
| [raport.md](raport.md) | podsumowanie całego projektu dla Adriana |

## Utrzymanie

- Zasad gry nie przepisujemy tu w całości, tylko w postaci przydatnej do kodu.
- Decyzje Adriana trafiają do CLAUDE.md, decyzje Claude'a do `decyzje.md`.
- Nieaktualne rzeczy usuwamy, historia jest w gicie.
