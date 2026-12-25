# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- Etapy 0 i 1 ukończone. Logiki gry jeszcze nie ma.
- Tryb samodzielny przygotowany, **czeka na sygnał startu od Adriana**.
- **Priorytet Adriana: dobra gra 1 na 1.** Kolejność etapów: 2, 3, 4, 5, 6, 8 (2 graczy), potem 7 i 8 (3-6 graczy). Termin: 2026-12-25, 10:00.
- Pierwszy krok po sygnale: włączyć `request_keep_awake` i budzik co godzinę (po restarcie laptopa ich nie ma), potem etap 2, plik `cards.py` z testami.
- Zadania w tle: brak. Najlepszy model: brak.
- Kolejność w etapie 2: karty i talia, ciało i stany organów, wirusy i szczepionki, terapie, tura i dobieranie, lista legalnych ruchów, wygrana.

## 2026-12-25

- Środowisko sprawdzone na laptopie Adriana: Python 3.13.13, torch 2.16.0+cpu, `.venv` ok. 1 GB.
- Próbny `MaskablePPO` (2048 kroków, zabawkowe środowisko) trwał 45 s razem z importami. To nie jest miara szybkości treningu Wirusa.
- Dodany `build-system` (uv_build), żeby `import wirus` działał bez kombinowania ze ścieżkami.
- Usunięty przykładowy `main.py` od uv (jest w pierwszym commicie).

- Laptop w chwili sprawdzania: bateria 17% bez ładowarki, ok. 1,7 GB wolnego RAM-u, PyCharm zajmował 1,9 GB.
- Zamknięcie klapy usypia laptopa na baterii, a z ładowarką nie. Aplikacja blokuje usypianie z bezczynności.
- Konto Pro bez dodatkowego użycia: po wyczerpaniu limitu 5-godzinnego praca staje do odnowienia.

## Pomiary

| Data | Co | Wynik |
|---|---|---|
| - | partie losowe na sekundę (etap 3) | do zmierzenia |
| - | kroki treningu na sekundę (etap 4) | do zmierzenia |
