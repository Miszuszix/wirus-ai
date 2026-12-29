# Tryb samodzielny: procedura

Uprawnienia i granice są w CLAUDE.md, w sekcji "Tryb samodzielny". Tu jest sposób pracy.

## Pętla

1. Weź najmniejszy sensowny krok z bieżącego etapu.
2. Napisz test, potem kod (przy silniku zawsze w tej kolejności).
3. `uv run pytest`.
4. Przejrzyj `git diff`: zgodność z CLAUDE.md, prostota, brak przypadkowych plików.
5. Commit.
6. Gdy zmienił się stan prac: popraw "Teraz" w dzienniku. Ma być zawsze aktualne, bo sesja może się urwać w dowolnej chwili.

## Koniec etapu

1. Sprawdź każdy punkt "Gotowe, gdy" osobno i zapisz zmierzone liczby w dzienniku.
2. Przeczytaj odpowiednią część CLAUDE.md od nowa i porównaj z kodem, nie z pamięcią.
3. Zleć świeżemu subagentowi przegląd, który ma **szukać błędów**, a nie potwierdzać, że jest dobrze. Każde znalezisko sprawdź sam, zanim coś zmienisz.
4. Oznacz etap w CLAUDE.md (✅ albo ⚠️ z powodem), zmień "Aktualny etap", zrób commit i lokalny tag: `git tag etap-2`.
5. Zaktualizuj główny `README.md` (wizytówka publicznego repo): liczby, tabela etapów, wykresy z `scripts/readme_charts.py`.
6. Przejdź do następnego etapu bez czekania, w kolejności z CLAUDE.md (priorytet 1 na 1, etap 7 na końcu).

## Gdy coś się psuje

- Najpierw odtwórz błąd testem lub ziarnem, potem szukaj przyczyny. Nie zgaduj poprawek na ślepo.
- Dwie nieudane próby tej samej naprawy: wróć do ostatniego działającego commita i spróbuj inaczej.
- Cofanie zapisanej zmiany: `git revert <commit>`. Niezapisane zmiany odrzucaj po nazwie pliku i tylko własne, po obejrzeniu `git diff`.
- Zakazane: `git reset --hard`, `git clean`, przepisywanie historii, usuwanie `.git`.
- Nie usuwaj ani nie osłabiaj testu, żeby przeszedł. Test zmieniamy tylko wtedy, gdy jest niezgodny z CLAUDE.md, a powód trafia do opisu commita.
- Trzy różne podejścia bez skutku: zapisz problem w dzienniku, wybierz prostszy wariant i idź dalej.

## Subagenci

- Do małych, zamkniętych zadań: testy według gotowej listy, przegląd modułu, sprawdzenie zapisu partii. Zwykle model Sonnet.
- Projekt, decyzje, trudne błędy i ocenę wyników robi główny Claude.
- Zlecenie zawiera: cel, pliki do przeczytania, pliki, które wolno zmienić, warunek ukończenia i zakazy z CLAUDE.md (tylko katalog projektu, bez commitów, bez pusha, bez instalowania).
- Najwyżej 2 naraz i nigdy dwóch na tych samych plikach. Zużywają ten sam limit konta, więc drobiazgi szybciej zrobić samemu.
- Raport subagenta to nie dowód. Przed commitem czytam diff i sam uruchamiam testy.

## Długie zadania

- Wszystko powyżej ok. 2 minut uruchamiaj w tle, z logiem w `runs/<nazwa>/`.
- Przed uruchomieniem napisz Adrianowi, ile to mniej więcej potrwa. Czas bierz z próby albo z dziennika, a jeśli nie ma z czego, napisz, że to nieznane.
- W trakcie treningu co jakiś czas podaj jego stan: ile minęło i ile zostało, aktualne wyniki z `runs/<nazwa>/progress.csv`, czy jest postęp. Do tego jedno-dwa zdania bez żargonu: co się teraz dzieje i po co.
- Treningi uruchamiaj przez `scripts/train.sh`: działa na kopii kodu, więc można edytować `src/`, i ma limit czasu. Każde inne zadanie w tle też dostaje `timeout`.
- Po uruchomieniu zadania w tle sprawdź po pierwszej ocenie, czy naprawdę idzie dalej.
- Przed pełnym treningiem zrób próbę na 1-2 minuty: czy działa, ile ma kroków na sekundę, ile bierze RAM-u. Z tego wylicz czas całości.
- Jeden trening naraz. W tym czasie rób lekkie rzeczy: kod, testy, dokumentację.
- Oceny i duże serie partii dziel na niezależne części z różnymi ziarnami, najwyżej 4 procesy, a przy trwającym treningu 1.
- Zostaw co najmniej ok. 1 GB wolnego RAM-u (`free -h`). Jeśli brakuje, zmniejsz liczbę środowisk. Nie zamykaj cudzych programów.
- Trening zapisuje checkpoint co najwyżej co 10 minut i umie z niego wznowić.
- Modeli nie nadpisuj: `models/<etap>-<opis>-<ziarno>/`. Najlepszy model wskazuje wpis w dzienniku. W gicie są tylko `models/najlepszy.npz` i `models/najlepszy-3-6.npz`, więc innego usuniętego modelu nie da się odzyskać.

## Limit konta i przerwania

- Konto ma limit 5-godzinny i tygodniowy, a praca może się przez niego zatrzymać w połowie. Dlatego: małe commity, aktualny dziennik, treningi w tle z checkpointami.
- Przy ok. 85% limitu 5-godzinnego: dokończ krok, zrób commit, zapisz "Teraz", a jeśli etap na to pozwala, uruchom w tle długi trening.
- Po wznowieniu przejdź "Start sesji" z [README.md](README.md) i sprawdź, czy zadania w tle żyją.
- Gdy narzędzie odmówi zgody: nie obchodź tego. Zapisz w dzienniku i zajmij się czymś innym.
