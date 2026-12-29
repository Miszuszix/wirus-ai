# wirus-ai

AI uczące się grać w grę karcianą **Wirus!** (Muduko / Tranjis Games) metodą PPO z curriculum learningiem.
Cel końcowy: doradca przy stole, który z 3 kart na ręce wskazuje najlepszy ruch i pokazuje statystyki.

Ten plik jest źródłem prawdy o projekcie. Stan na 2026-12-30.

**Aktualny etap: 0-8 ukończone, gra i doradca działają dla 2-6 graczy (podsumowanie: `docs/raport.md`). Etap 9: pierwsze podejście dało remis z obecnym modelem, wybór modelu czeka na Adriana. Etap 10 ukończony (`docs/strategie.md`). Etap 11 ukończony (`wirus.web.server`). Etap 12 ⚠️: nowy model nie przebił obecnego, zostaje `najlepszy-3-6.npz`. Następny krok wybiera Adrian.**

**Tryb: sygnał startu etapu 9 od Adriana 2026-12-28.**

## Jak czytać ten plik

| Znacznik | Znaczenie |
|---|---|
| **[A]** | ustalił lub potwierdził Adrian |
| **[I]** | wynika z instrukcji gry |
| **[S]** | sprawdzone (w repo, w PyPI, w dokumentacji) |
| **[W]** | wniosek Claude'a z powyższych, nie potwierdzony osobno |
| **[P]** | propozycja Claude'a, do zmiany lub akceptacji |

Gdy instrukcja i ustalenia Adriana się różnią, **wygrywają ustalenia Adriana**.

## Zasady pracy dla Claude'a

- **Niczego nie zakładaj.** Jeśli czegoś nie ma w tym pliku, zapytaj. [A] W trybie samodzielnym, gdy nie ma kogo zapytać, działa procedura z sekcji "Tryb samodzielny". [P]
- Claude pisze kod, Adrian go czyta i zadaje pytania. [A]
- Adrian zna podstawy Pythona [A], więc kod ma być prosty: bez sprytnych skrótów, z komentarzem przy nieoczywistych miejscach. [P]
- **Nazwy w kodzie po angielsku, komentarze po polsku.** [A]
- Rozmowa po polsku, luźno i bezpośrednio. Wyraźnie oddzielaj to, co sprawdzone, od domysłów. [A]
- Pracujemy etapami, po kolei. Po sygnale startu Claude przechodzi do następnego etapu sam, gdy spełni warunek "Gotowe, gdy". [A]
- Nie podpowiadaj sieci strategii: ma ją odkryć sama (patrz "Cel dalszego rozwoju" i "Uwagi o strategii"). [A]
- Gdy zapadnie nowa decyzja, zaktualizuj ten plik, w tym linię "Aktualny etap". [P]
- **Po każdej małej zmianie w kodzie Claude sam robi commit, bez pytania i bez pusha**, żeby dało się wrócić do poprzedniej wersji. Push na `main` wolno mu zrobić na koniec każdego etapu. [A]
- **Informuj Adriana w trakcie pracy:** [A]
  - co jakiś czas napisz, w jakim stanie jest trening;
  - przed długą komendą napisz, ile mniej więcej potrwa;
  - co jakiś czas napisz prostymi słowami, na chłopski rozum, co się teraz dzieje w projekcie.
- **`README.md` to wizytówka repo, które od 2026-12-29 jest publiczne.** Claude aktualizuje je sam: po każdym etapie, nowym modelu i ważnym wyniku poprawia liczby, tabelę etapów i wykresy (`scripts/readme_charts.py`). [A] Pisze prosto, dla kolegów Adriana, i podaje tylko zmierzone wyniki, także te słabe. [P]
- Repo jest publiczne, więc do commitów nie trafiają hasła, prywatne dane ani zapisy partii z ludźmi. [P]
- Notatki robocze Claude'a są w `docs/`, zacznij od `docs/README.md`. Claude prowadzi je sam i dba o ich aktualność. [A]

## Tryb samodzielny

Adrian oddał Claude'owi pełną kontrolę nad projektem i chce go zostawiać na noc. [A] Szczegółowa procedura: `docs/tryb-samodzielny.md`.

**Priorytet: dobra gra 1 na 1. Gra na więcej osób dopiero potem.** [A] Kolejność prac: [P]
1. Etapy 2-6 dla 2 graczy: poprawny silnik, boty, trening, ocena, granie w terminalu.
2. Etap 8 w wersji dla 2 graczy.
3. Etap 7 (3-6 graczy) i doradca dla 3-6 graczy, po zakończeniu punktów 1 i 2.

Miejsca w sieci na 5 przeciwników rezerwujemy mimo to od początku (patrz "Ustalenia techniczne").

**Termin pierwszej sesji: 2026-12-25, godz. 10:00.** [A] Na ten czas: [P]
- Cel sesji to punkty 1 i 2. Etapu 7 w niej nie zaczynaj: wolny czas idzie na mocniejszy model 1 na 1.
- Treningi 1 na 1 mają razem najwyżej ok. 4 godziny. Lecą w tle, a w tym czasie powstają części, które na model nie czekają (granie w terminalu, doradca).
- Gdy brakuje czasu, najpierw siła gry 1 na 1 i granie w terminalu, potem doradca.
- Od 9:30 nic nowego nie zaczynaj: zatrzymaj treningi z zapisem, puść testy, zrób commit, zaktualizuj dziennik i napisz `docs/raport.md` z prawdziwym stanem, także gdy projekt nie jest skończony.

**Co Claude robi sam** [A]
- Rozwija kod, testuje, sprawdza własną pracę i zgodność z tym plikiem.
- Commituje, a w razie problemów cofa zmiany.
- Pracuje od sygnału startu, aż projekt będzie skończony albo minie podany termin.
- Może zlecać mniejsze zadania subagentom (np. Sonnet), ale sam ich pilnuje i odpowiada za wynik.

**Granice**
- Pracuj tylko w katalogu tego projektu, nigdzie indziej. [A]
- Push tylko na koniec etapu, zwykły, na `main`. [A] Bez `--force` i bez innych zmian na GitHubie, w tym `remote`. [P]
- Bez `sudo`, zmian w systemie i w ustawieniach Claude'a. [P]
- Bez nowych zależności: obecne biblioteki wystarczą. Jeśli jakaś okaże się niezbędna, zapisz to w `docs/decyzje.md` i idź dalej inną drogą. [P]
- Zasady gry i ustalenia oznaczone [A] zmienia tylko Adrian. Test, który nie zgadza się z zasadami, naprawia się w kodzie, a nie przez zmianę zasad. [P]

**Gdy czegoś brakuje, a Adriana nie ma** [P]
1. Sprawdź ten plik i `docs/decyzje.md`.
2. Sprawa techniczna (kodowanie stanu, akcje, nagroda, parametry): zdecyduj sam i zapisz powód w `docs/decyzje.md`.
3. Luka w zasadach gry: wybierz wariant najbliższy instrukcji, zrób z niego przełącznik lub jedno łatwe do zmiany miejsce, zapisz w "Pytaniach otwartych" i pracuj dalej.
4. Nie stój w miejscu. Zatrzymaj się dopiero, gdy nic więcej nie da się zrobić bez Adriana.

**Uczciwość** [P]
- Etap jest ukończony tylko wtedy, gdy warunek "Gotowe, gdy" został zmierzony. Wynik i liczba partii trafiają do `docs/dziennik.md`.
- Jeśli celu nie da się osiągnąć w limicie prób, zapisz prawdziwy wynik i oznacz etap ⚠️, a nie ✅.

**Projekt jest skończony, gdy** [P]
- wszystkie 5 punktów z "Co ma powstać" działa i zostało sprawdzone przez uruchomienie,
- etapy 2-8 są oznaczone ✅ albo ⚠️ z opisem,
- wszystkie testy przechodzą, a `README.md` tłumaczy, jak wszystko uruchomić,
- `docs/raport.md` podsumowuje dla Adriana: co działa, jakie są wyniki, czego nie udało się zrobić, jakie decyzje zapadły bez niego i co powinien sprawdzić sam.

## Cel dalszego rozwoju (2026-12-28)

- Adriana najbardziej ciekawi, **jakie strategie bot odkryje sam**, znając tylko zasady i grając. [A]
- Model ma być przy tym **naprawdę mocny**: narzędzie, które wygrywa ze zwykłymi ludźmi. 100% wygranych nie oczekujemy, bo gra jest losowa. [A]
- **Żadnych podpowiedzi strategii**, także o Błędzie lekarskim. Nie poprawiamy sieci ręcznie, nawet gdy konkretny nawyk przegrywa z człowiekiem. [A] W praktyce [P]:
  - nie wmawiamy sieci, że jakiejś karty już nie ma, i nie dajemy nagród za konkretne zagrania;
  - nie ustawiamy przeciwników tak, żeby uczyli gry przeciw wybranej karcie (np. bot, który zawsze trzyma Błąd);
  - bot regułowy ma ręcznie pisane reguły, więc w nowym treningu służy tylko do oceny, a nie jako przeciwnik.
- Wolno poprawiać program wokół sieci (doradca, symulacje, interfejs), jeśli nie narzuca to stylu gry. [A dla reguły wyboru w doradcy, P dla reszty]

## Kontekst

- Projekt dla siebie, bez terminu. [A]
- Inspiracja: filmik, w którym ktoś nauczył model prowadzić auto w programie, używając uczenia maszynowego, curriculum learningu i prawdopodobnie PPO. Adrian zakładał, że to Unity; nie zostało to sprawdzone, linku nie ma. [A]
- Początkowo miała to być gra typu makao. Ostatecznie wybrany został Wirus!. [A]
- Adrian zwykle gra przy stole z ludźmi, 2026-12-24/25 grali w 6 osób. [A]

### Co Adrian już umie

Cała jego wiedza o AI pochodzi z dwóch repo ze studiów [A]. Zawartość sprawdzona w kodzie [S]:

- **https://github.com/Miszuszix/Sise** (Java): układanka przesuwna, algorytmy BFS, DFS (limit głębokości 20) i A* z heurystykami Hamminga i Manhattan. Klasy `State`, `Node`, `Graph`, `Main`.
- **https://github.com/Miszuszix/Sise-neurony** (Java, DeepLearning4j): perceptron wielowarstwowy do regresji. 2 wejścia, jedna warstwa ukryta (domyślnie 10 neuronów, ReLU), 2 wyjścia, strata MSE, optymalizator Adam, standaryzacja danych. Trening na danych statycznych, test na dynamicznych.
- Zna też RRT. [A]

Co się przenosi [W]: stan gry i lista legalnych ruchów (jak `State` i `generatePossibleMoves`), sieć MLP, epoki, batch, learning rate, Adam.
Co jest nowe [W]: uczenie ze wzmocnieniem. Nie ma poprawnych odpowiedzi w danych, sieć uczy się z nagrody za wynik partii.

## Zasady gry

### Talia: 68 kart [I], liczby terapii sprawdzone przez Adriana na prawdziwej talii [A]

| Rodzaj | czerwony | zielony | niebieski | żółty | wielokolorowy | Razem |
|---|---|---|---|---|---|---|
| Organ | 5 (serce) | 5 (żołądek) | 5 (mózg) | 5 (kość) | 1 | 21 |
| Wirus | 4 | 4 | 4 | 4 | 1 | 17 |
| Szczepionka | 4 | 4 | 4 | 4 | 4 | 20 |

| Terapia | Sztuk |
|---|---|
| Przeszczep | 3 |
| Złodziej organów | 3 |
| Epidemia | 2 |
| Rękawica lateksowa | 1 |
| Błąd lekarski | 1 |
| **Razem** | **10** |

W pudełku są też czyste karty na własne zasady [I]. Nie wliczają się do 68 kart i nie używamy ich [W].

### Przygotowanie i cel

- 2-6 graczy, każdy dostaje 3 karty. [I]
- Zaczyna losowy gracz. [A]
- Wygrywa ten, kto pierwszy ma **4 zdrowe organy, każdy inny**. Zdrowy = sterylny, zaszczepiony lub uodporniony, czyli bez wirusa. [I]
- Organ wielokolorowy liczy się jako jeden z czterech. Ciało może mieć 5 organów, jeśli jeden jest wielokolorowy; do wygranej wystarczą 4 zdrowe. [I]
- Wygrana następuje **natychmiast, także w cudzej turze** (np. ktoś Przeszczepem da komuś czwarty zdrowy organ). [A]
- Dwóch graczy nie może wygrać jednocześnie. Przeszczep, Złodziej i Błąd lekarski tylko przenoszą organy między dwoma graczami, a przed ruchem żaden z nich nie miał 4 zdrowych, więc razem mają najwyżej 6. Epidemia innym tylko psuje organy, a pozostałe karty zmieniają jedno ciało. [W]

### Tura

1. **Zagraj 1 kartę ALBO odrzuć od 1 do 3 kart.** Nie da się spasować. [I, A]
2. Dobierz do 3 kart. [I]
3. Tura następnego gracza. [I]

**Koniec talii:** stos odrzuconych jest **tasowany** i staje się nową talią. [A] (Instrukcja mówi, żeby tylko odwrócić stos bez tasowania. Gramy z tasowaniem.)
Jeśli talia skończy się w trakcie dobierania, tasujemy stos i dobieramy resztę. [W]

### Organy

- **Na start kładziesz je tylko w swoim ciele.** [A] Instrukcja nie zabrania wprost położenia organu u przeciwnika, więc w silniku jest to przełącznik, domyślnie wyłączony (patrz "Ustalenia techniczne").
- Nie możesz mieć dwóch takich samych organów. [I]

### Wirusy i szczepionki

- **Można je zagrywać i na swoje, i na cudze organy.** [A]
- Karta kładziona **na organ** musi pasować do koloru organu. Wielokolorowy wirus i wielokolorowa szczepionka pasują do każdego organu, a do wielokolorowego organu pasuje każdy wirus i każda szczepionka. [I]
- Karta, która **znosi się** z kartą leżącą na organie, musi pasować do koloru organu albo leżąca karta musi być wielokolorowa (szczegóły pod tabelą). [I, A]

| Stan organu | Zagrany wirus | Zagrana szczepionka |
|---|---|---|
| sterylny | staje się zarażony | staje się zaszczepiony |
| zarażony (1 wirus) | organ zniszczony, wszystkie 3 karty na stos | wyleczony, wirus i szczepionka na stos |
| zaszczepiony (1 szczepionka) | szczepionka zniszczona, obie karty na stos, organ sterylny | staje się uodporniony |
| uodporniony (2 szczepionki) | niedozwolone | niedozwolone |

[I]

- Położona karta nie zmienia koloru wielokolorowego organu. [I]
- **Wielokolorowy organ uodparniają dowolne dwie szczepionki**, także w tym samym kolorze albo wielokolorowe. [A] (Instrukcja pisze o "dwóch różnych".)
- **Wielokolorowego wirusa leczy dowolna szczepionka**, a **wielokolorową szczepionkę niszczy dowolny wirus**, na organie każdego koloru. [I, A]
- **Druga taka sama karta** (drugi wirus niszczący organ, druga szczepionka uodparniająca) jest kładziona na organ, a nie na leżącą kartę, więc musi pasować do **koloru organu** albo być wielokolorowa. [A dla wirusa; W dla szczepionki, z tej samej zasady]

Przykład: zwykły czerwony organ, na którym leży już jedna karta. Co można zagrać?

| Leży na organie | Wirus | Szczepionka |
|---|---|---|
| czerwony wirus | czerwony, wielokolorowy (niszczy organ) | czerwona, wielokolorowa (leczy) |
| wielokolorowy wirus | czerwony, wielokolorowy (niszczy organ) | **dowolna** (leczy) |
| czerwona szczepionka | czerwony, wielokolorowy (niszczy szczepionkę) | czerwona, wielokolorowa (uodparnia) |
| wielokolorowa szczepionka | **dowolny** (niszczy szczepionkę) | czerwona, wielokolorowa (uodparnia) |

### Terapie

Działają od razu, potem idą na stos odrzuconych. [I]

- **Przeszczep:** zamienia dwa organy między **dowolnymi dwoma graczami, także dwoma innymi niż zagrywający**. [A] Organy przechodzą razem z leżącymi na nich kartami. [W] Kolor i stan nie mają znaczenia, ale żaden nie może być uodporniony i nikt nie może po zamianie mieć dwóch takich samych organów. [I]
- **Złodziej organów:** kradniesz organ innego gracza do swojego ciała, sterylny, zaszczepiony lub zarażony. Nie uodporniony i nie taki, jaki już masz. [I]
- **Epidemia:** przenosisz swoje wirusy na organy innych graczy. [I]
  - Cel musi być sterylny (nie zaszczepiony, nie zarażony, nie uodporniony) i pasować kolorem do wirusa. [I, A]
  - **Musisz przenieść największą możliwą liczbę wirusów.** Rozłożenie, przy którym zostaje u ciebie wirus, choć inne przeniosłoby więcej, jest niedozwolone. Wybierasz tylko spośród rozłożeń przenoszących maksimum. [A]
  - Przykład: masz wirusa żółtego i wielokolorowego na dwóch organach, a przeciwnik ma sterylny żółty i czerwony. Żółty musi iść na żółty, a wielokolorowy na czerwony. [A]
  - Wirus, który nie ma dokąd iść, zostaje u ciebie, a kartę nadal wolno zagrać. [A]
  - Na jeden organ trafia najwyżej jeden wirus, bo po pierwszym nie jest już sterylny. [W]
- **Rękawica lateksowa:** wszyscy inni odrzucają całą rękę. W swojej najbliższej turze tylko dobierają 3 karty i nic nie zagrywają. [I]
- **Błąd lekarski:** zamieniasz całe swoje ciało z ciałem innego gracza, razem z wirusami, szczepionkami i uodpornionymi organami. Ciało może być puste. [I]
- **Terapia bez efektu** (np. Epidemia bez wirusów): teoretycznie wolno ją zagrać, ale wychodzi na to samo co odrzucenie. [A] W silniku nie robimy z tego osobnego ruchu, zostaje odrzucenie. [P]

### Co widać, a czego nie

| Informacja | Widoczna? |
|---|---|
| Ciała wszystkich graczy | tak [I] |
| Własna ręka | tak [I] |
| Ręce innych | nie [W] |
| Zagrane terapie | tak, widać, że zeszły [A] |
| Karty ze zniszczonego organu | tak [A] |
| Wirus i szczepionka, które się zniosły | tak, bo leżały na stole [W] |
| Karty odrzucone z ręki przez innych | nie [A] |
| Karty innych odrzucone przez Rękawicę | nie [A] |
| Karty, które sam odrzuciłem lub straciłem | tak, znam je [A] |

- Stos odrzuconych leży rewersem do góry i nie wolno go przeglądać. [A]
- Bot dostaje tylko to, co widziałby gracz na jego miejscu. Może liczyć karty, które widział. [W]
- Po przetasowaniu znane odrzucone karty wracają do talii, więc liczenie trzeba wtedy zaktualizować. [W]

### Uwagi o strategii (wiedza Adriana, NIE wpisywać do nagrody ani sieci)

- Można zaszczepić cudzy organ, żeby go potem ukraść. [A]
- Wielokolorowe organy wydają się mieć wartość dopiero pod koniec gry. [A]
- Instrukcja radzi jak najszybciej uodparniać organy. [I]

Przydadzą się do porównania z tym, co odkryje AI.

## Co ma powstać

Wszystko poniżej: [A]

1. Granie z botem w terminalu.
2. Wykresy postępów uczenia.
3. Podgląd, jak boty grają ze sobą.
4. **Doradca przy stole:** Adrian podaje liczbę graczy (2-6), swoje karty i ruchy wszystkich przy stole, a dostaje najlepszy ruch ze swoich 3 kart.
5. Przy każdym ruchu szansa wygranej i statystyki wyjaśniające, dlaczego jest najlepszy.

Na początku graficznego interfejsu nie wybrał. Od 2026-12-28 chce prostego GUI, ale dopiero po skończeniu modelu (etap 11). [A]

### Ograniczenia, o których trzeba pamiętać [W]

- Szansa wygranej będzie **szacunkiem**: rozgrywamy wiele symulowanych partii z wylosowanymi nieznanymi kartami i liczymy wygrane. Zakłada to, że przeciwnicy grają jak bot, a ludzie mogą grać inaczej.
- Sieć nie wyjaśni ruchu słowami. "Dlaczego" to porównanie ruchów: szansa wygranej, typowa liczba zdrowych organów po kilku turach, jak często przeciwnik psuje dane zagranie.
- Gra ma dużo losowości, bot nigdy nie będzie wygrywał zawsze.
- Wynik oceniamy względem liczby graczy. Przy równych graczach średnia wygranych to 1/n: 50% w 2 osoby, ok. 17% w 6 osób.

## Ustalenia techniczne

- Python, terminal, bez Unity.
- Uczenie: `gymnasium` jako środowisko, `MaskablePPO` z `sb3-contrib`. PPO nie piszemy od zera. [P]
- **Maskowanie akcji:** sieć wybiera tylko z legalnych ruchów. [P]
- Mała sieć MLP, trening na procesorze. [P]
- Czas treningu nieznany, zmierzymy go, gdy będzie silnik.
- Gracze od początku trzymani jako **lista**, żeby przejście na 3+ osób nie wymagało pisania silnika od nowa. [P]
- Sieć ma miejsca na 5 przeciwników, puste wyzerowane i wyłączone maską. Zakładaliśmy **jeden model dla 2-6 graczy**, ale po nauce większych stołów gra 1 na 1 lekko osłabła, więc są dwa: `models/najlepszy.npz` (2 graczy) i `models/najlepszy-3-6.npz`. Programy wybierają same (D6 w `docs/decyzje.md`). [P]
- Silnik gry nie zależy od bibliotek AI. [P]
- **Rezerwacja miejsc w sieci od pierwszego treningu**, żeby rozbudowa nie zmieniała jej rozmiaru: [A]
  - wejścia i wyjścia na 5 przeciwników, także przy treningu 1 na 1;
  - wyjścia na ruch "połóż organ u gracza X", zablokowane maską.
- **Przełącznik "organ u przeciwnika":** domyślnie wyłączony. [A] Po włączeniu trzeba model douczyć, bo zablokowanych ruchów nigdy nie próbował i na początku ocenia je przypadkowo. [W]
  - Możliwe zastosowania [W]: dać przeciwnikowi organ, żeby Epidemia miała gdzie przenieść wirusa, albo rozbudować jego ciało przed Błędem lekarskim.
- Losowość zawsze z podanym ziarnem (seed), żeby dało się odtworzyć partię. [P]

Kodowanie stanu, lista akcji i nagroda **nie są jeszcze zaprojektowane**. Projektuje je Claude w etapie 4 i zapisuje w `docs/decyzje.md`. Nagroda nie może podpowiadać strategii.

### Sprzęt i narzędzia [A]

- Omarchy 4.6.3-1 (Linux oparty na Arch [W])
- AMD Ryzen 5 4500U, 6 rdzeni; zintegrowana grafika, bez NVIDIA
- 7,11 GiB RAM. Mało, więc uważać na liczbę równoległych środowisk przy treningu. [W]
- Systemowy Python 3.15.3; można używać `uv`
- PyCharm
- Repo GitHub `wirus-ai`, publiczne od 2026-12-29 (wcześniej prywatne)

### Wersja Pythona: 3.13 przez uv [P]

Sprawdzone w PyPI 2026-12-25 [S]:

| Pakiet | Wersja | Deklarowane wersje Pythona |
|---|---|---|
| stable-baselines3 | 2.9.2 | 3.10-3.13 |
| sb3-contrib | 2.9.2 | 3.10-3.13 |
| gymnasium | 1.4.0 | 3.10-3.14 |
| torch | 2.16.0 | 3.11-3.15 |
| numpy | 2.5.5 | 3.12-3.15 |
| matplotlib | 3.11.2 | 3.11-3.14 |
| pytest | 9.2.0 | 3.10-3.15 |

Systemowego 3.15 nie deklarują stable-baselines3, sb3-contrib, gymnasium ani matplotlib. Może zadziałać, ale nie ma po co ryzykować. 3.13 deklarują wszystkie. Systemowego Pythona nie ruszamy.

Ten zestaw (Python 3.13.18, wersje z tabeli, torch z PyPI) zainstalował się w środowisku Claude'a i przeszedł krótki próbny trening `MaskablePPO` na procesorze. [S] Na laptopie Adriana działa ten sam zestaw z Pythonem 3.13.13 i torch 2.16.0+cpu z `download.pytorch.org`; krótki próbny trening `MaskablePPO` też przeszedł (2026-12-25). [S]

## Etapy projektu

Etapy 0 i 1 oraz start kodu w etapie 2 ustalił Adrian. Kolejność "najpierw PPO 1 na 1, potem więcej graczy" też jest jego decyzją. Etapy 9-12 dopisane 2026-12-28: GUI po skończeniu modelu to decyzja Adriana [A], podział to propozycja. Trening etapu 12 równolegle z etapami 10 i 11 Adrian zatwierdził 2026-12-29. [A] Dokładny podział etapów 2-8 oraz progi i limity w "Gotowe, gdy" to propozycja. [P]

"Dolna granica" oznacza dolny koniec 95% przedziału ufności odsetka wygranych. Miejsca startowe zawsze losowe, ziarna inne niż w treningu.

### ✅ Etap 0: środowisko (robi Adrian)

**Ukończony 2026-12-25**, polecenie sprawdzające wypisało `3.13.13 False OK`. [S] Repo jest połączone z GitHubem. [S]

1. Zainstaluj narzędzia:
   ```bash
   sudo pacman -S --needed git uv github-cli
   ```
2. Zaloguj się do GitHuba, utwórz prywatne repo i wejdź do niego:
   ```bash
   gh auth login
   gh repo create wirus-ai --private --clone
   cd wirus-ai
   ```
3. Utwórz projekt z Pythonem 3.13 (uv sam go pobierze):
   ```bash
   uv init --bare --python 3.13
   uv python pin 3.13
   ```
4. Dopisz na końcu `pyproject.toml` wersję PyTorcha tylko na procesor, bez zbędnych bibliotek do kart NVIDIA:
   ```toml
   [tool.uv.sources]
   torch = [{ index = "pytorch-cpu" }]

   [[tool.uv.index]]
   name = "pytorch-cpu"
   url = "https://download.pytorch.org/whl/cpu"
   explicit = true
   ```
5. Zainstaluj biblioteki:
   ```bash
   uv add torch gymnasium stable-baselines3 sb3-contrib matplotlib
   uv add --dev pytest
   ```
6. Skopiuj ten plik do głównego katalogu repo jako `CLAUDE.md` (wielkimi literami, tak szuka go Claude Code).
7. W PyCharmie otwórz katalog `wirus-ai` i jako interpreter wybierz `.venv/bin/python`.

**Gotowe, gdy** to polecenie wypisze `3.13.x`, `False` i `OK`:
```bash
uv run python -c "import sys, torch, gymnasium, sb3_contrib; print(sys.version.split()[0], torch.cuda.is_available(), 'OK')"
```

### ✅ Etap 1: struktura plików i katalogów

**Ukończony 2026-12-25**, `uv run pytest` działa. [S]

Same katalogi i puste pliki, bez logiki gry:

```
wirus-ai/
  CLAUDE.md
  README.md
  .gitignore          # .venv, modele, logi
  pyproject.toml
  docs/               # notatki robocze Claude'a
  src/wirus/
    engine/           # karty, stan gry, legalne ruchy, efekty
    bots/             # losowy, regułowy, później model
    rl/               # środowisko, trening, ocena
    cli/              # podgląd, gra w terminalu, doradca
  tests/
  models/             # zapisane modele (w gicie tylko najlepszy.npz i najlepszy-3-6.npz)
  runs/               # logi i wykresy (poza gitem)
```

**Gotowe, gdy** Adrian zaakceptuje strukturę, a `uv run pytest` się uruchamia.

### ✅ Etap 2: silnik gry 1 na 1 (tu zaczyna się kod)

**Ukończony 2026-12-25.** Cała lista przypadków ma testy, 10 000 losowych partii bez błędu, osobny przegląd porównał ruchy z naiwną wersją zasad na 150 000 stanów bez rozbieżności. Znaleziony w przeglądzie błąd w `sample_game` (wiedza o stosie) naprawiony. [S]

- Karty, rozdanie, tura, efekty wszystkich kart, wygrana.
- Lista wszystkich legalnych ruchów w danej sytuacji.
- Testy trudnych przypadków: wielokolorowe organy, wirusy i szczepionki (tabela z przykładem), Epidemia z maksymalnym przeniesieniem, uodpornienie, wygrana w cudzej turze, tura po Rękawicy, tasowanie stosu.

**Gotowe, gdy:**
- cała lista z `docs/silnik-przypadki.md` ma testy i wszystkie przechodzą;
- 10 000 partii z losowymi ruchami przechodzi bez złamania niezmienników z tego pliku;
- osobny przegląd kodu względem "Zasad gry" nie znajduje rozbieżności.

Silnik trzyma graczy jako listę i zna zasady dla 2-6 osób, ale w tym etapie najważniejsze jest 1 na 1.

### ✅ Etap 3: boty bez uczenia i podgląd

**Ukończony 2026-12-25.** Regułowy wygrywa z losowym 99,6% (95%: 99,4-99,7%, 5000 partii). Zapis 260 partii sprawdzony ruch po ruchu niezależnym skryptem `scripts/check_watch_log.py`. [S] Adrian jeszcze nie oglądał podglądu.

- Bot losowy: tysiące partii, żeby sprawdzić, że nic się nie wywala, zawsze jest 68 kart, a partie się kończą.
- Bot regułowy z ręcznie pisanymi regułami: przeciwnik i punkt odniesienia dla PPO.
- Podgląd partii ruch po ruchu w terminalu.

**Gotowe, gdy:**
- bot regułowy wygrywa z losowym 1 na 1: dolna granica powyżej 60% z co najmniej 5000 partii;
- podgląd działa, a zapis co najmniej 20 partii został sprawdzony ruch po ruchu z zasadami.

Adrian obejrzy podgląd, gdy będzie miał czas. To nie wstrzymuje pracy, ale trafia do `docs/raport.md` jako rzecz do sprawdzenia.

### ✅ Etap 4: środowisko dla PPO

**Ukończony 2026-12-25.** Oba testy przechodzą, trening robi ok. 3000 kroków na sekundę. [S]

- Zaprojektowanie i zakodowanie stanu, akcji, maski i nagrody.
- Od razu z zarezerwowanymi miejscami (patrz "Ustalenia techniczne").

**Gotowe, gdy:**
- test potwierdza, że maska to dokładnie lista legalnych ruchów z silnika;
- test potwierdza, że obserwacja nie zdradza cudzych kart ani kolejności talii;
- krótki próbny trening działa i znamy jego szybkość na laptopie Adriana.

### ✅ Etap 5: trening 1 na 1

**Ukończony 2026-12-25.** 3 podejścia, ok. 3 h 50 min. Model wygrywa z losowym 99,9% (95%: 99,8-100,0%) i z regułowym 71,1% (70,2-72,0%), po 10 000 partii. Cel dodatkowy też spełniony. [S]

- Curriculum: coraz trudniejsi przeciwnicy, czyli bot losowy, potem regułowy, na końcu starsze wersje modelu (self-play).
- Curriculum po kartach (najpierw prostsza talia, potem terapie) było pomysłem przy makao. Decyduje Claude: spróbować dopiero wtedy, gdy trening na pełnej talii utknie.
- Wykresy postępów.

**Gotowe, gdy** model wygrywa z losowym: dolna granica powyżej 60% z co najmniej 5000 partii. Cel dodatkowy: dolna granica powyżej 50% z regułowym (niegwarantowane, przez losowość przewaga może być mała).

**Limit:** najwyżej 4 podejścia do treningu, razem do 8 godzin. Potem bierzemy najlepszy model, zapisujemy prawdziwy wynik i idziemy dalej.

### ✅ Etap 6: ocena i granie 1 na 1

**Ukończony 2026-12-25.** Wyniki są w dzienniku, `wirus.cli.play` rozegrał 79 pełnych partii z losowym i błędnym wejściem. [S] Adrian jeszcze nie grał.

- Odsetek wygranych liczony z tysięcy partii.
- Granie z modelem w terminalu.

**Gotowe, gdy** w dzienniku są wyniki z co najmniej 5000 partii przeciw każdemu botowi, a pełna partia w terminalu daje się rozegrać od początku do końca, także przy błędnie wpisanych danych.

### ✅ Etap 7: więcej graczy (po etapie 8 dla 2 graczy)

**Ukończony 2026-12-25.** 1 podejście, ok. 2,5 h. Z botami losowymi model wygrywa 99,1 / 98,3 / 97,7 / 96,3% przy 3 / 4 / 5 / 6 osobach, z regułowymi 46,0 / 38,4 / 32,6 / 28,4% (równa gra: 33,3 / 25 / 20 / 16,7%), po 10 000 partii. Dla 2 graczy został osobny, starszy model. Słaby punkt: atakuje prawie tylko następnego gracza (dziennik). [S]

- Po kolei 3, 4, 5 i 6 osób [A], na końcu trening z losową liczbą graczy 2-6 [P].
- Ocena osobno dla każdej liczby graczy.

**Gotowe, gdy** dla każdej liczby graczy 3-6 dolna granica jest powyżej 1/n przy stole z botami losowymi (co najmniej 5000 partii). Wynik przy stole z botami regułowymi też zapisujemy. Wynik 1 na 1 nie może wyraźnie spaść, inaczej zostają osobne modele.

**Limit:** najwyżej 4 podejścia, razem do 10 godzin.

### ✅ Etap 8: doradca przy stole (najpierw 2 graczy, po etapie 7 także 3-6)

**Dla 2 graczy ukończony 2026-12-25**, `wirus.cli.advise`. Zapisane partie wpisane przez terminal zgadzają się z silnikiem przed każdym ruchem, odpowiedź przychodzi w ok. 8 sekund. [S] Dla 3-6 graczy ukończony tego samego dnia: cała partia 6-osobowa (128 tur, 9 cofnięć) zgadza się z silnikiem, najdłuższa zmierzona odpowiedź to 9,1 s. [S]

- Wpisywanie ruchów wszystkich graczy, najlepszy ruch, szansa wygranej i statystyki.
- Doradca zna tylko to, co widzi Adrian: cudzych kart na ręce nie da się mu podać ani podejrzeć.
- Musi dać się poprawić źle wpisany ruch.

**Gotowe, gdy:**
- zapisana wcześniej partia dla 2 graczy (a po etapie 7 także dla 6) daje się w całości wprowadzić, a stan stołu w doradcy zgadza się z silnikiem po każdym ruchu;
- przy każdym ruchu widać szansę wygranej z niepewnością i porównanie z innymi ruchami;
- odpowiedź przychodzi w czasie znośnym przy stole, celujemy w 10 sekund.

### Etap 9: mocniejszy model 1 na 1, bez podpowiedzi

Powód: w partii z człowiekiem (2026-12-28) model przegrał, nie kładąc ani jednego organu. Czekał na zamianę ciał, a przeciwnik trzymał Błąd lekarski na ręce. Pomiary są w dzienniku. Kierunek ustalił Adrian (mocny model, zero podpowiedzi), szczegóły poniżej to propozycja. [P]

- Kilka modeli uczonych **od zera z różnych ziaren**, które potem grają też ze sobą. Dziś model gra głównie ze sobą i łatwo utrwala jeden styl.
- W treningu przeciwnikami są tylko bot losowy (na start) i inne sieci. Bot regułowy zostaje do oceny.
- Nagroda bez zmian: tylko wygrana i przegrana.
- Najpierw krótka próba, z której wyliczymy czas całości.

**Gotowe, gdy**, po 10 000 partii na wynik:
- nowy model wygrywa z obecnym `najlepszy.npz`: dolna granica powyżej 50%;
- z botem regułowym nie jest wyraźnie gorszy niż obecny (71,1%);
- wynik z przeciwnikiem trzymającym Błąd lekarski jest zmierzony i zapisany. To tylko sprawdzian, nie część treningu.

**Limit:** najwyżej 4 podejścia, razem do 10 godzin. Jeśli nowy model nie będzie lepszy, zostaje obecny.

**Kolejność po etapie 9 (2026-12-29):** trening etapu 12 rusza w tle zaraz po etapie 9, a równolegle powstają etapy 10 i 11. [A]

### ✅ Etap 10: jakie strategie odkrył bot

**Ukończony 2026-12-29 dla gry 1 na 1**, opis w `docs/strategie.md`: 6 strategii, każda z liczbami z co najmniej 5000 partii i przykładową partią. [S] Stoły 3-6 osób można opisać po etapie 12.

Dla Adriana to najciekawsza część. [A] Zakres: [P]

- Statystyki stylu każdego modelu: co zagrywa, co trzyma i jak długo, co odrzuca, czym kończy partie.
- Porównanie modeli z różnych ziaren: czy wymyśliły to samo.
- Porównanie z "Uwagami o strategii" i z radami z instrukcji.
- Przykładowe partie do obejrzenia w podglądzie.

**Gotowe, gdy** w `docs/` jest opis odkrytych strategii prostym językiem, a każda ma liczby z co najmniej 5000 partii i przykład.

### ✅ Etap 11: proste GUI do doradcy

**Ukończony 2026-12-29** jako strona otwierana na laptopie i telefonie (wybór Adriana) [A]: `uv run python -m wirus.web.server`. Losowa partia 6-osobowa (722 wpisy) wprowadzona w przeglądarce samymi kliknięciami zgadza się z silnikiem po każdym wpisie, ruch przeciwnika to najwyżej 3 kliknięcia (Epidemia może wymagać więcej). [S] Na prawdziwym telefonie sprawdzi Adrian, bo wymaga to otwarcia zapory.

Po skończeniu modelu. [A] Powód: wpisywanie skrótów i ruchów co turę jest męczące już 1 na 1, a przy 6 osobach byłoby jeszcze gorzej. [A] Zakres: [P]

- Karty i cele wybiera się kliknięciem, bez skrótów. Odrzucenie kart przez przeciwnika to jedno kliknięcie w liczbę.
- Od razu dla 2-6 graczy, z cofaniem i poprawianiem starszych wpisów.
- Korzysta z tego samego `TableTracker` i `Advisor` co terminal, bez drugiej wersji zasad.
- Każda partia zapisuje się do osobnego pliku, żeby dało się policzyć wyniki z ludźmi i analizować przegrane.
- Bez nowych zależności: `tkinter` działa w obecnym środowisku [S]. Okno na laptopie czy strona otwierana też z telefonu: zapytać Adriana na początku etapu.

**Gotowe, gdy** całą zapisaną partię 6-osobową da się wprowadzić samymi kliknięciami, stan zgadza się z silnikiem po każdym ruchu, a zwykły ruch przeciwnika to najwyżej 3 kliknięcia.

### ⚠️ Etap 12: mocniejszy model dla 3-6 graczy

**Zakończony 2026-12-30 bez osiągnięcia celu**, 1 podejście, ok. 8,7 h. Przy stole z obecnym modelem nowa sieć wygrywa 28,5 / 23,8 / 19,8 / 16,8% przy 3 / 4 / 5 / 6 osobach (równa gra: 33,3 / 25 / 20 / 16,7%), po 10 000 partii. Zostaje obecny model. Nowa sieć nie bije już tylko następnego gracza (37% ataków zamiast 82%), ale nie gra przez to lepiej. [S] Miała za sobą ok. połowę nauki obecnego modelu (28,5 mln kroków do 55 mln), więc douczenie mogłoby jeszcze pomóc. [W]

Ta sama metoda co w etapie 9. [P] Obecny model atakuje prawie tylko następnego gracza (dziennik, etap 7).

**Gotowe, gdy** dla każdej liczby graczy 3-6 nowy model jest lepszy od `najlepszy-3-6.npz`: przy stole, gdzie reszta to obecny model, dolna granica powyżej 1/n z co najmniej 10 000 partii.

### Przez cały czas: partie z ludźmi

Jedyny sprawdzian prawdziwego celu, bo boty nie grają jak ludzie. [W] Adrian zapisuje partie, Claude je analizuje i prowadzi wynik w dzienniku. [P] Kilka partii niczego nie dowodzi: przy 30 niepewność to nadal ok. ±18 pkt proc. [W]

## Pytania otwarte

Nowe wątpliwości co do zasad dopisuj tutaj i pytaj Adriana, zanim powstanie kod. W trybie samodzielnym zapisz też, jaki wariant działa tymczasowo i gdzie go zmienić.

- **Pusta talia i pusty stos naraz.** Możliwe tylko teoretycznie, przy 6 graczach, gdy prawie wszystkie karty leżą na stole. [W] Propozycja: gracz dobiera tyle, ile jest, i gra dalej. [P] Działa tymczasowo, dopóki Adrian nie zdecyduje inaczej.
