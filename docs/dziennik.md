# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- **Etap 9: podejście 1 skończone 2026-12-29, wynik to praktycznie remis z `najlepszy.npz`** (sekcja "Etap 9", "Po rundzie 3"). Najlepszy zapis: `models/etap9-final/step0026411008.npz` (poza gitem!). Czeka na decyzję Adriana, czy ma zastąpić obecny. Do tego czasu `models/najlepszy.npz` bez zmian. Z limitu 10 h zostało ok. 1,5 h.
- **Etap 12: podejście 1 skończone 2026-12-30, cel nieosiągnięty** (sekcja "Etap 12", "Po rundzie 3"). `models/najlepszy-3-6.npz` zostaje. Zużyte ok. 8,7 h z 10 h, więc na drugie podejście potrzebna zgoda Adriana. Nowa sieć: `models/etap12-final/step0017694720.npz` (poza gitem!).
- **Następny krok wybiera Adrian:** sieć 1 na 1 z pamięcią ruchów (propozycja Claude'a, od zera, ok. 8 h) albo douczenie nowej sieci na 3-6 osób.
- Etap 10 skończony 2026-12-29: `docs/strategie.md` (skrypty `play_style.py`, `strategy_facts.py`, `habit_value.py`). 
- Etap 11 skończony 2026-12-29: strona `wirus.web.server` (D9). Sprawdzian klikający całą partię w przeglądarce: `scripts/check_web.py`. Nie sprawdzone na prawdziwym telefonie: zaporę musi otworzyć Adrian (polecenie w README).
- Pomysł na kolejne podejście 1 na 1: pamięć ostatnich ruchów przeciwnika na wejściu sieci (`docs/strategie.md`, "Słaby punkt"). Uczenie od zera, a z limitu etapu 9 zostało ok. 1,5 h, więc wymaga zgody Adriana.
- Zrobione 2026-12-28: analiza pierwszej partii z człowiekiem i poprawka reguły wyboru w doradcy (D5).
- Modele w gicie: `models/najlepszy.npz` = `models/etap5-c/step0024903680.npz` (2 graczy), `models/najlepszy-3-6.npz` = `models/etap7-a/step0022216704.npz` (3-6 graczy).

## Etap 12

**Po rundach 1 i 2** (trzy sieci od zera, każda ok. 94 min i ok. 10,7 mln kroków). Wygrane przy stole, gdzie reszta to `najlepszy-3-6.npz`, 6000 partii na wynik, błąd ok. ±1 pkt proc.:

| Sieć | 3 | 4 | 5 | 6 |
|---|---|---|---|---|
| `etap12-liga-1` | 27,0% | 20,3% | 17,8% | 15,8% |
| `etap12-liga-2` | 26,8% | 20,8% | 17,7% | 15,0% |
| `etap12-liga-3` | 25,6% | 20,9% | 17,8% | 15,1% |
| równa gra | 33,3% | 25,0% | 20,0% | 16,7% |

- Wszystkie są słabsze od obecnego modelu, najbardziej przy 3 osobach. Szybkie oceny z treningu były o 1-2 pkt proc. za dobre.
- Z obecnym modelem różnic między nimi praktycznie nie ma. Między sobą (2000 partii na wynik) `liga-1` wypada najsłabiej, a `liga-2` i `liga-3` remisują.
- Do rundy 3 wybrana `liga-2`: minimalnie lepsza od `liga-3` z obecnym modelem, ale to w granicach błędu, więc wybór jest umowny.

**Po rundzie 3** (łowca 1, 45 min, łowca 2, 116 min; razem 17,7 mln kroków sieci końcowej, zaczynającej z `liga-2`). Obaj łowcy tylko remisowali z ofiarą.

- Wybór: 8 zapisów po 5000 partii na stół. Powolny wzrost do końca, wybrany ostatni.
- Ocena na nowych ziarnach, 10 000 partii na wynik, błąd ok. ±0,9 pkt proc.:

| Graczy | Nowa przy stole z obecnymi | Obecny przy stole z nowymi | Równa gra | Nowa z regułowymi | Obecny z regułowymi (etap 7) |
|---|---|---|---|---|---|
| 3 | 28,5% | 32,3% | 33,3% | 47,2% | 46,0% |
| 4 | 23,8% | 24,4% | 25,0% | 38,2% | 38,4% |
| 5 | 19,8% | 18,8% | 20,0% | 31,8% | 32,6% |
| 6 | 16,8% | 15,3% | 16,7% | 27,3% | 28,4% |

- **Warunek ukończenia niespełniony przy żadnym stole.** Przy 3 osobach nowa jest wyraźnie słabsza, przy 4 trochę, przy 5 i 6 to remis.
- Obecny model wśród nowych też wygrywa rzadziej niż 1/n, najbardziej przy 5 i 6 osobach. Czyli to nie jest prosta drabinka "lepszy i gorszy": samotny gracz o innym stylu traci w obie strony.
- Kogo atakuje (`scripts/measure_targets.py`, 6 osób, sam ze sobą, 400 partii), 1 to następny gracz: obecny 82 / 12 / 4 / 1 / 0%, nowa 37 / 35 / 15 / 5 / 8%. Nauka od zera przy dużych stołach usunęła nawyk z 1 na 1, ale nie dała przez to silniejszej gry.
- Domysł, niesprawdzony: gdy cały stół bije następnego, rozkładanie ataków przy 3 osobach się nie opłaca, bo nikt nie hamuje sąsiada.
- **Porównanie nie było równe pod względem nauki.** Obecny model ma za sobą 55 mln kroków (33 mln 1 na 1 i 22 mln przy stołach 2-6), a nowa sieć 28,5 mln (5,6 + 5,2 + 17,7). Reszta z ok. 8,7 h poszła na dwie pozostałe sieci i dwóch łowców. Obecny uczył się też z botem regułowym.
- Wnioski: 1 na 1 nowa sieć miała więcej nauki niż obecna (43 mln do 33 mln) i wyszedł remis, więc tam dłuższa nauka raczej nic nie da. Przy 3-6 osobach wyniki powoli rosły do końca, więc douczenie mogłoby jeszcze pomóc. Ile dała każda z przyczyn, nie było mierzone.

## Etap 9

- Próba `proba9-a` (4 min od zera, 0,87 mln kroków, bez bota regułowego w treningu): 59,2% z regułowym, 38,3% z `najlepszy.npz` (1000 partii na wynik). Tempo ok. 3300 kroków/s.
- `scripts/measure_holding.py` odtwarza pomiar z partii 1: `najlepszy.npz` z regułowym trzymającym Błąd 68,1% (66,9-69,3, 6000 partii), wcześniej 68,3%.

- "Trzyma Błąd i zagra go tylko dla natychmiastowej wygranej" znaczy w praktyce "nie zagra nigdy": zamiana ciał nie może dać wygranej od razu, bo przeciwnik z 4 zdrowymi organami już by wygrał. Liczby z partii 1 są poprawne, ale mierzą kartę zablokowaną na ręce.
- `scripts/play_style.py` (na etap 10) pokazuje styl. Próba, 3000 partii ze sobą: po 5 swoich turach `najlepszy.npz` ma na stole 1,04 organu, bot regułowy 1,93. Organ kładzie w 34,5% tur, w których może (regułowy 89,7%). Błąd czeka u niego na ręce średnio 6,1 tury.

- `etap9-solo-1` (45 min, 8,4 mln kroków): z `najlepszy.npz` **44,1%** (42,7-45,5, 5000 partii, nowe ziarna). Szybkie oceny pokazywały 47-50%: używają stale tych samych 1000 rozdań, więc cała krzywa może być przesunięta o ok. 3 pkt proc. Do wniosków tylko mecze na innych ziarnach. To poziom `etap5-b` (44,7% z `najlepszy.npz`), osiągnięty bez bota regułowego.
- Styl `etap9-solo-1` ze sobą (1500 partii, wstępnie): 1,77 organu po 5 turach, organ kładzie w 50,6% możliwych tur, Błąd czeka 3,7 tury.

**Po rundzie 1** (trzy sieci od zera, po 45 min, ok. 8,4 mln kroków). Turniej, 2500 partii na parę, błąd ok. ±2 pkt proc., wiersz wygrywa z kolumną:

| | solo-1 | solo-2 | solo-3 | `najlepszy` |
|---|---|---|---|---|
| solo-1 | - | 49,8% | 47,5% | 44,1% |
| solo-2 | 50,2% | - | 49,9% | 45,8% |
| solo-3 | 52,5% | 50,1% | - | 45,0% |

- Ten sam ruch w tej samej sytuacji (`scripts/compare_choices.py`, 8180 sytuacji): różne ziarna 70-71%, dwa kolejne zapisy jednej sieci 87%. Ten sam rodzaj ruchu: 81-82% i 92%.
- Styl ogólny jest prawie taki sam (1500 partii każda ze sobą): organ, gdy można, 46-60% (`najlepszy` 34,5%), Błąd czeka 3,2-3,7 tury (`najlepszy` 6,1), odrzucenia 34-37% ruchów (`najlepszy` 48,6%).
- Wniosek: ziarno zmienia szczegóły, a nie strategię ani siłę. Runda 2 może przez to dać mało. Jeśli po niej nie będzie wyraźnego zysku nad rundą 1, następny krok to sieć ucząca się wyłącznie ogrywać najlepszą (nagroda dalej tylko za wynik).

**Po rundzie 2** (każda sieć jeszcze 45 min, ok. 8,2 mln kroków). Turniej, 3000 partii na parę, błąd ok. ±1,8 pkt proc.:

| | liga-1 | liga-2 | liga-3 | solo-1 | solo-2 | solo-3 | `najlepszy` |
|---|---|---|---|---|---|---|---|
| liga-1 | - | 49,1% | 48,7% | 54,8% | 52,0% | 52,4% | 47,1% |
| liga-2 | 50,9% | - | 49,9% | 55,1% | 54,2% | 53,7% | 46,8% |
| liga-3 | 51,3% | 50,1% | - | 54,0% | 53,2% | 54,6% | 48,5% |

- Runda 2 dała zysk: sieci po niej wygrywają z sieciami po rundzie 1 średnio 53,8%. Nie wiadomo, ile z tego dali rywale, a ile sama dłuższa nauka i większe paczki, bo nie było próby bez rywali.
- Do `najlepszy.npz` nadal trochę brakuje (47,5% średnio).
- Do rundy 3 idzie `etap9-liga-3`. Różnica do `liga-2` jest w granicach błędu.
- Runda 3: `scripts/league_final.py etap9 etap9-liga-3 etap9-liga-2 etap9-liga-1` (to samo polecenie wznawia), postęp w `runs/etap9-final/liga.txt`.

**Po rundzie 3** (łowca 1, 45 min, łowca 2, 115 min; razem 29,4 mln kroków sieci końcowej). Łowca 1 skończył remisem z ofiarą (49,6%), łowca 2 wygrywał ok. 52% (szybkie oceny).

- Wybór: 22 zapisy po 10 000 partii z `najlepszy.npz`. Do 22,5 mln kroków 49,6-50,6%, od 23,5 mln 51,0-51,9%. Wybrany `step0026411008` (51,9%, z góry wiadomo, że to zawyżone przez wybór).
- Szybkie oceny pokazywały odwrotnie: 52-53% w środku i 48-49% na końcu. Stałe 1000 rozdań nie nadaje się do porównywania zapisów, potrzebne są duże mecze na innych ziarnach.
- Ocena na nowych ziarnach, w nawiasie 95%:

| Mecz | Nowy | `najlepszy.npz` | Partie |
|---|---|---|---|
| nowy z `najlepszy.npz` | **50,6%** (50,1-51,1) | | 40 000 |
| z regułowym | 68,8% (68,4-69,3) | 70,4% (70,0-70,9) | 40 000 |
| z losowym | 99,9% (99,8-99,9) | | 40 000 |
| z regułowym trzymającym Błąd | 69,9% (69,0-70,8) | 69,0% (68,0-69,8) | 10 000 |
| z tym drugim modelem, który trzyma Błąd | 82,2% (81,5-83,0) | 82,1% (81,3-82,8) | 10 000 |

- Próg "dolna granica powyżej 50%" jest spełniony ledwo i tylko dzięki 40 000 partii. Przy zapisanych w planie 10 000 wynik 50,6% by go nie spełnił. Z regułowym nowy jest gorszy o 1,6 pkt proc. To mało, ale nie przypadek.
- Styl (5000 partii ze sobą): 1,47 organu po 5 turach (obecny 1,03), organ, gdy można, 41% (34%), odrzucenia 43% ruchów (49%), Błąd czeka 4,8 tury (6,2). Nowy buduje trochę szybciej, ale to ten sam kierunek: im dłuższa nauka, tym więcej odrzucania.
- Wniosek: dwie sieci uczone zupełnie inaczej (jedna z botem regułowym, druga bez) doszły do tej samej siły. Dłuższa nauka tą metodą raczej nie da już dużo.

## Partie z ludźmi

| Data | Graczy | Kto grał za radą doradcy | Wynik |
|---|---|---|---|
| 2026-12-28 (data analizy) | 2 | Adrian | przegrana, 0 organów przeciw 4 |

**Partia 1** (zapis ma Adrian, `gra_z_czlowiekiem.txt`, poza gitem). Przeciwnik wiedział, że bot liczy na Błąd lekarski, i trzymał go na ręce do końca. W talii brakowało ok. 9 kart, ale nie doszło do tasowania, więc jeśli były przypadkowe, nie miało to znaczenia. W zapisie tury 7 i 8 Czarka to naprawdę odrzucenie po 2 karty, a nie 1 i 3.

- W 9 z 13 tur dało się położyć organ, model nie położył żadnego, a 9 odrzucił.
- Model gra pod zamianę ciał. Z botem regułowym zagrywa Błąd w 45% partii (3000 partii), w 66% przypadków z pustym ciałem. Wygrywa wtedy 91% partii, bez zagrania 56%.
- Najdroższe tury: 12 (organ zielony 56,0%, zagrane odrzucenie 45,5%), 11 (58,9% i 54,6%) i 10 (56,5% i 53,3%). W turach 6 i 13 odrzucenie było lepsze. Po 4200 symulacji na ruch, błąd ok. ±1,5. Założenia: przeciwnik gra jak bot regułowy i trzyma Błąd, a my dalej gramy siecią, która uważa, że Błędu już nie ma.

Wygrane obecnego modelu, gdy przeciwnik ma Błąd od początku i zagrałby go tylko dla natychmiastowej wygranej (6000 partii na wynik, błąd ok. ±1,2). "Bez Błędu" to ta sama sieć, której podano, że karta już zeszła:

| Przeciwnik | Model | Model "bez Błędu" |
|---|---|---|
| regułowy, trzyma Błąd | 68,3% | 76,5% |
| ten sam model, trzyma Błąd | 77,1% | 87,9% |
| regułowy, zwykła gra | 70,5% | 68,4% |
| ten sam model, zwykła gra | 49,2% | 48,8% |

- To diagnoza, a nie poprawka do wdrożenia: Adrian nie chce podpowiadać strategii (CLAUDE.md, "Cel dalszego rozwoju").
- Trzymanie Błędu nie jest ogólnie mocne: bot regułowy, który ma go od początku, wygrywa z modelem 42%, gdy normalnie go zagrywa, a 31%, gdy trzyma (5000 partii).
- Symulacje losują rękę przeciwnika od nowa, więc nie widzą, że ktoś długo trzyma kartę.

**Poprawka reguły wyboru w doradcy (D5).** W 61 losowych sytuacjach 1 na 1 (4000 symulacji każda) nowa i stara reguła ani razu nie wybrały inaczej, więc różnica zdarza się rzadko (poniżej ok. 6% decyzji), a jej zysk nie jest zmierzony. W partii 1 dotyczyła jednej tury z 13. Po powtórzeniu tej tury (12) ulubiony ruch sieci nie odpadł i doradca znów polecił odrzucenie. Poprawka usuwa więc przypadkowy wybór, ale nie zmienia stylu gry.

## Etap 7

Wynik końcowy, `najlepszy-3-6.npz`, jeden model przeciw reszcie stołu (10 000 partii na wynik, świeże ziarna, w nawiasie 95%):

| Graczy | Z losowymi | Z regułowymi | Ze starym modelem 1 na 1 | Równa gra |
|---|---|---|---|---|
| 3 | 99,1% (98,9-99,3) | 46,0% (45,0-47,0) | 44,1% (43,1-45,1) | 33,3% |
| 4 | 98,3% (98,0-98,5) | 38,4% (37,4-39,3) | 38,9% (38,0-39,9) | 25,0% |
| 5 | 97,7% (97,3-97,9) | 32,6% (31,6-33,5) | 38,8% (37,8-39,7) | 20,0% |
| 6 | 96,3% (95,9-96,6) | 28,4% (27,5-29,3) | 36,1% (35,2-37,1) | 16,7% |

- Podejście 1 `etap7-a`: start z `etap5-c`, 22,2 mln kroków, 152 min. Po 12 minut na stoły 3-6, potem losowo 2-6. Ostatni zapis wybrany z 3 meczami po 12 000 partii na innych ziarnach; różnice między zapisami są w granicach błędu.
- 1 na 1 nowy model ze starym: 48,9% (48,0-49,8, 12 000 partii). Dlatego zostają dwa modele (D6).
- Od ok. 9 mln kroków postęp jest powolny.

Kogo atakuje model (6 osób, sam ze sobą, 400 partii): 85% ataków idzie w następnego gracza, w ostatniego w kolejce prawie nic (13 z 4282). Diagnoza: ten sam model z atakami przekierowanymi na gracza z największą liczbą zdrowych organów, te same rozdania, 6000 partii:

| Stół | Bez zmian | Na lidera | Losowy cel |
|---|---|---|---|
| 3, reszta regułowi | 45,4% | 47,5% | 43,5% |
| 6, reszta regułowi | 27,3% | 29,4% | 27,7% |
| 3, reszta model | 33,7% | 32,7% | 28,3% |
| 6, reszta model | 16,6% | 17,0% | 14,0% |

Wniosek: atak na następnego to głównie sensowna taktyka, ale przeciw innym graczom niż on sam model traci ok. 2 pkt proc. (każdy wynik ma błąd ok. ±1,2). To pewnie nawyk z 1 na 1: dalekich miejsc prawie nie próbuje. Drugie podejście: start od zera albo z wyższą entropią, bez stołu 2-osobowego.

Doradca, 6 osób (`check_advisor.py 6 1 8 6`): 128 tur zgodnych z silnikiem, 9 cofnięć, najdłuższa odpowiedź 8,2 s, średnio 5400 symulacji. Najtrudniejsze sytuacje z 60 partii (do 150 ruchów): najdłużej 9,1 s. Przy 50 ruchach wychodzi tylko ok. 90 symulacji na ruch, czyli niepewność ok. ±9 pkt proc.

Symulacje względem samej sieci przy 6 osobach (`measure_decisions.py --players 6`, 134 sytuacje, 5400 symulacji), zysk na decyzję w pkt proc.:

| Metoda | Zysk | Inny ruch niż sieć |
|---|---|---|
| najwyższy wynik | +0,90 (±0,78) | 69% |
| wynik + zdanie sieci (D5) | +0,82 (±0,71) | 11% |

Zasada D5 zostaje: zysk taki sam, a rady rzadziej zależą od przypadku.

Punkt wyjścia, model 1 na 1 przy większym stole (2000 partii na wynik):

| Graczy | Z losowymi | Z regułowymi | Równa gra |
|---|---|---|---|
| 3 | 96,0% | 33,4% | 33,3% |
| 4 | 93,7% | 28,4% | 25,0% |
| 5 | 90,1% | 20,2% | 20,0% |
| 6 | 86,9% | 13,2% | 16,7% |

- Silnik: po 3000 losowych partii dla 3, 4, 5 i 6 graczy z kontrolą niezmienników, zero błędów.
- Model 1 na 1 atakuje prawie tylko gracza na miejscu 1 (757 z 794 ataków przy 6 osobach), bo innych miejsc nigdy nie widział.
- Samo skopiowanie wag na miejsca 2-5, bez uczenia, pogarsza grę (4 osoby, regułowi: 27,4% -> 11,7%, 3000 partii). Gry 1 na 1 nie zmienia.
- Próba 2 x 6 minut (po 0,5 mln kroków, stoły 2-6, ocena 2500 partii z regułowymi): start z kopiowaniem wag jest wyraźnie gorszy, więc usunięty z kodu.

| Start | 2 | 3 | 4 | 5 | 6 graczy |
|---|---|---|---|---|---|
| zwykły | 71,0% | 36,1% | 31,9% | 23,8% | 18,5% |
| z kopiowaniem | 70,8% | 29,6% | 13,5% | 9,3% | 8,7% |

- Pierwsza próba treningu wisiała 75 minut i nie dała wyniku: w jej trakcie zmieniłem nazwę funkcji w `arena.py`, procesy oceny padły, a `multiprocessing.Pool` czekał bez końca. Teraz pada z błędem, a długie treningi startują przez `scripts/train.sh` (kopia kodu, limit czasu).

## Podejścia do treningu (etap 5)

| Podejście | Ustawienia | Kroki, czas | Szybka ocena (1000 partii) |
|---|---|---|---|
| 1 `etap5-a` | domyślne, sieć 256x256, 16 środowisk, ziarno 1 | 6,2 mln, 41 min | regułowy 66,1%, losowy 99,9% |
| 2 `etap5-b` | jak wyżej + `--sort-colors`, 64 środowiska w 5 procesach | 8,1 mln, 41 min | regułowy 67,6%, losowy 99,8% |
| 3 `etap5-c` | start z `b`, rundy 65 tys. kroków, paczki 4096, lr 2,5e-4 -> 2e-5, entropia 0,01 -> 0,002 | 24,9 mln, 148 min | regułowy 72,2%, losowy 100%, `b` 53,6% (2000 partii) |

Duże mecze na nowych ziarnach (`wirus.cli.match`):

| Mecz | Wynik | Partie |
|---|---|---|
| `a` z regułowym | 64,2% (62,9-65,6) | 5000 |
| `b` z regułowym | 66,0% (64,7-67,3) | 5000 |
| `b` z `a` | 53,8% (52,8-54,7) | 10 000 |
| `c` (ostatni zapis) z regułowym | **71,1%** (70,2-72,0) | 10 000 |
| `c` z losowym | **99,9%** (99,8-100,0) | 10 000 |
| `c` z `b` | **55,3%** (54,0-56,7) | 5000 |

`c` wybrany z 5 ostatnich zapisów meczami po 10 000 partii, a wyniki w tabeli są z innych ziaren.

Symulacje względem samej sieci (`scripts/measure_decisions.py`, model `b`, 160 sytuacji), zysk na decyzję w pkt proc.:

| Metoda | Zysk | Inny ruch niż sieć |
|---|---|---|
| 1500 symulacji, najwyższy wynik | -0,15 (±0,36) | 62% |
| 1500 symulacji + zdanie sieci | +0,04 (±0,16) | 6% |
| 8000 symulacji, najwyższy wynik | +0,32 (±0,32) | 55% |
| 8000 symulacji + zdanie sieci | +0,25 (±0,21) | 12% |

Szybkość doradcy na rozgrzanym laptopie (84°C): ok. 880 symulacji/s na 6 procesach.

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
| 12-25 | etap 2: losowe partie 1 na 1 z kontrolą niezmienników po każdym ruchu | 10 000 bez błędu, 21 s na 4 procesach, średnio 115 tur |
| 12-25 | to samo dla 3 i 6 graczy | po 1000 bez błędu |
| 12-25 | losowe partie bez kontroli, 1 proces | ok. 500/s |
| 12-25 | etap 3: regułowy z losowym | 99,6% (95%: 99,4-99,7), 5000 partii |
| 12-25 | etap 3: zapis podglądu sprawdzony niezależnym skryptem | 260 partii, 16 862 ruchy, zero niezgodności |
| 12-25 | etap 4: szybkość treningu, 16 środowisk, 4 wątki | ok. 3000 kroków/s, ok. 15 kroków na partię |
| 12-25 | próba `proba1`, 1 minuta, 180 tys. kroków | 99,4% z losowym, 39,7% z regułowym (1000 partii) |
