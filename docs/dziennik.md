# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- Etapy 0 i 1 ukończone. Logiki gry jeszcze nie ma.
- Następny krok: etap 2 (silnik 1 na 1), dopiero po zgodzie Adriana.
- Kolejność w etapie 2 (propozycja): karty i talia, ciało i stany organów, wirusy i szczepionki, terapie, tura i dobieranie, lista legalnych ruchów, wygrana.

## 2026-12-25

- Środowisko sprawdzone na laptopie Adriana: Python 3.13.13, torch 2.16.0+cpu, `.venv` ok. 1 GB.
- Próbny `MaskablePPO` (2048 kroków, zabawkowe środowisko) trwał 45 s razem z importami. To nie jest miara szybkości treningu Wirusa.
- Dodany `build-system` (uv_build), żeby `import wirus` działał bez kombinowania ze ścieżkami.
- Usunięty przykładowy `main.py` od uv (jest w pierwszym commicie).

## Pomiary

| Data | Co | Wynik |
|---|---|---|
| - | partie losowe na sekundę (etap 3) | do zmierzenia |
| - | kroki treningu na sekundę (etap 4) | do zmierzenia |
