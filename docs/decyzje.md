# Decyzje podjęte bez Adriana

Najnowsze na górze. Tylko decyzje, które Adrian mógłby chcieć zmienić, bez drobiazgów. Gdy Adrian coś potwierdzi, przenieś to do CLAUDE.md jako [A] i usuń stąd.

Szablon:

```
## D<numer>. <tytuł> (<data>, etap <n>)
- Decyzja:
- Dlaczego:
- Odrzucone możliwości:
- Jak zmienić: <plik lub ustawienie>, <czy trzeba uczyć model od nowa>
```

## D9. Doradca jako strona (2026-12-29, etap 11)

- Decyzja: strona zamiast okna wybrał Adrian. Serwer to `http.server` z Pythona, strona to jeden plik HTML, bez nowych zależności.
- Partia to lista wpisów. Stan stołu zawsze powstaje przez odtworzenie ich w `TableTracker`, więc poprawienie starego wpisu przelicza resztę. Gdy późniejszy wpis przestaje pasować, strona pyta, czy usunąć go i wszystko po nim.
- Strona nie zna zasad: dostaje od serwera listę dozwolonych ruchów i miejsc do kliknięcia.
- Adres ma 4-cyfrowy kod (`runs/partie/kod.txt`), żeby ktoś w tej samej sieci nie obejrzał ręki. To ochrona przed ciekawskimi przy stole, a nie prawdziwe zabezpieczenie: połączenie jest nieszyfrowane.
- Do każdego własnego ruchu zapisuje się rada i szansa wygranej, do późniejszej analizy partii z ludźmi.
- Jak zmienić: `src/wirus/web/`, model bez zmian.

## D8. Etap 12: liga od zera, tylko stoły 3-6 osób (2026-12-29)

- Decyzja: ta sama metoda co w D7, ale każda partia ma losowo 3, 4, 5 albo 6 graczy, po równo. Start od zera, bez stołu 2-osobowego i bez bota regułowego w treningu.
- Dlaczego: obecny model 3-6 zaczynał z sieci 1 na 1, która znała tylko jedno miejsce przeciwnika, i do dziś atakuje prawie tylko następnego gracza. Gra 1 na 1 ma osobny model (D6), więc ten stół nie jest potrzebny.
- Szybka ocena: jeden nowy model przeciw reszcie stołu złożonej z `najlepszy-3-6.npz` (kolumny `old_3` do `old_6`), dodatkowo z botami regułowymi. Koniec fazy z botem losowym: 80% wygranych przy 3 osobach.
- Limit taki jak w etapie 9: najwyżej 4 podejścia, razem do 10 godzin.
- Odrzucone możliwości: start z `etap7-a` (przeniósłby stary nawyk), stopniowe zwiększanie stołu (sieć znów zaczęłaby od jednego miejsca).
- Jak zmienić: `--tables` w `src/wirus/rl/train.py` i `scripts/league.py`, trzeba uczyć od nowa.

## D7. Liga trzech sieci zamiast jednej (2026-12-28, etap 9)

- Decyzja:
  - Runda 1: trzy sieci od zera (ziarna 1, 2, 3), po 45 minut: bot losowy, potem od razu self-play.
  - Runda 2: 40% partii z dwiema pozostałymi sieciami, reszta z własnymi wersjami. Trenują na zmianę po 15 minut, 3 kolejki.
  - Runda 3: najlepsza z turnieju uczy się dalej na przemian z łowcami (sieci grające tylko z nią, żeby ją ogrywać), a na końcu dostaje 2 godziny z malejącą szybkością uczenia i entropią. Łowców dołożyłem, bo trzy ziarna odkryły prawie ten sam styl.
  - Całość liczę jako jedno podejście z limitu 4, a czas wszystkich rund razem wchodzi do limitu 10 godzin.
- Dlaczego: jedna sieć grająca ze sobą utrwala jeden styl. Rywale z innych ziaren mogą go ukarać, a nikt nie musi podpowiadać, za co.
- Bot regułowy i `najlepszy.npz` nie są przeciwnikami w treningu, tylko w ocenie. Pilnuje tego test w `tests/test_league.py`.
- Odrzucone możliwości: start z `etap5-*` (uczyły się na bocie regułowym).
- Jak zmienić: `src/wirus/rl/league.py`, `scripts/league.py` i `scripts/league_final.py`, trzeba uczyć od nowa.

## D6. Dwa modele: osobny dla 2 graczy, osobny dla 3-6 (2026-12-25, etap 7)

- Decyzja: `models/najlepszy.npz` gra 1 na 1, `models/najlepszy-3-6.npz` przy większych stołach. Programy wybierają same.
- Dlaczego: po nauce przy większych stołach model wygrywa 1 na 1 ze starym 48,9% (95%: 48,0-49,8, 12 000 partii). Strata jest mała, ale gra 1 na 1 ma priorytet, a drugi plik nic nie kosztuje.
- Trening: start z modelu 1 na 1, po 12 minut na stoły 3, 4, 5 i 6 osób (60% partii przy bieżącym rozmiarze, reszta przy mniejszych), potem losowo 2-6. Pula przeciwników od nowa.
- Odrzucone możliwości: jeden model dla 2-6 graczy; skopiowanie wag przeciwnika na pozostałe miejsca (wyraźnie gorsze w próbie, patrz dziennik).
- Jak zmienić: `default_model` w `src/wirus/cli/common.py`, model bez zmian.

## D5. Doradca: zdanie sieci rozstrzyga, gdy symulacje nie widzą różnicy (2026-12-25, etap 8)

- Decyzja: polecany ruch to nie po prostu ten z najwyższym odsetkiem wygranych. Spośród ruchów, których symulacje nie odróżniają od najlepszego (95%), wybieramy ten, który woli sieć.
- Poprawka z 2026-12-28, za zgodą Adriana: sieć rozstrzyga tylko wtedy, gdy któremuś z tych ruchów daje co najmniej 10%. Inaczej wygrywa najwyższy wynik symulacji. Wcześniej, gdy ulubiony ruch sieci odpadł w symulacjach, decydowało porównanie wartości typu 0,07% i 0,0001%.
- Dlaczego: błąd symulacji bywa większy niż różnice między ruchami, więc najwyższy wynik to często przypadek. Przy 100 rozdaniach na decyzję wybór po samym wyniku przegrywał z siecią bez symulacji (9 z 26 partii, mała próba). Dokładny pomiar jest w dzienniku. Przy 6 osobach obie metody dały podobny zysk (ok. 0,8-0,9 pkt proc. na decyzję).
- Jak zmienić: `rank` i `NETWORK_SAYS_YES` w `src/wirus/rl/advisor.py`, model bez zmian.

## D4. Trening: ustawienia i przeciwnicy (2026-12-25, etap 5)

- Decyzja: fazy losowy -> regułowy -> self-play. Następna faza zaczyna się po 90% wygranych z losowym, a potem 45% z regułowym. W self-play przeciwnikiem jest w 30% partii bot regułowy, w 35% najnowsza wersja modelu, w 35% jedna z 12 ostatnich.
- Dlaczego: sam self-play potrafi kręcić się w kółko, a bot regułowy jest stałym punktem odniesienia.
- Podejście 3 startuje z wag podejścia 2, z większymi rundami oraz malejącą szybkością uczenia i entropią (`--lr-end`, `--entropy-end`). Kolory są podawane sieci w stałej kolejności (`--sort-colors`), bo mają identyczne zasady.
- Odrzucone możliwości: curriculum po kartach (niepotrzebne, trening na pełnej talii ruszył od razu).
- Jak zmienić: `opponents_for` i `NEXT_PHASE_AT` w `src/wirus/rl/train.py`, trzeba uczyć od nowa.

## D3. Stan, akcje i nagroda (2026-12-25, etap 4)

- Decyzja:
  - Nagroda tylko za wynik: +1 wygrana, -1 przegrana, 0 w trakcie i po przekroczeniu limitu 400 tur.
  - 437 akcji. Przeszczep i Epidemia są wybierane w kilku krokach, reszta w jednym.
  - 391 liczb na wejściu: stół, moja ręka, jaka część każdej karty jest jeszcze niewidoczna, wielkość talii i stosu, wybór w toku.
  - Sieć dostaje policzone karty (to, co gracz może policzyć sam) i liczbę zdrowych organów (wynika wprost ze stołu). Niczego o tym, co jest dobre.
- Dlaczego: nagroda za organy podpowiadałaby strategię, a Epidemia ma za dużo wariantów na osobne akcje.
- Odrzucone możliwości: osobna akcja na każdą kombinację, nagrody pośrednie.
- Jak zmienić: `src/wirus/rl/actions.py`, `observation.py`, `env.py`. Każda zmiana rozmiaru lub znaczenia wymaga uczenia od nowa.

## D2. Drobne ustalenia w silniku (2026-12-25, etap 2)

- Decyzja: karta to liczba 0-19, ciało to lista 5 miejsc. Za "terapię bez efektu" (nie ma jej na liście ruchów) uznaję też: Przeszczep dwóch identycznych organów, Błąd lekarski przy identycznych ciałach i Rękawicę, gdy nikt inny nie ma kart. Rozłożenia Epidemii, które dają identyczny stół, liczą się jako jeden ruch.
- Dlaczego: prosto i szybko, a zagranie takiej karty wychodzi na to samo co odrzucenie. Jedyna różnica: zagraną kartę widzą wszyscy, a odrzuconej nie.
- Jak zmienić: `src/wirus/engine/moves.py`, model można dalej używać.

## D1. Tylko obecne biblioteki (2026-12-25, przed etapem 2)

- Decyzja: wykresy z matplotlib, logi treningu do CSV, terminal na zwykłym `print` i `input`.
- Dlaczego: wystarcza do wszystkich pięciu celów i niczego nie trzeba pobierać w nocy.
- Odrzucone możliwości: tensorboard, rich, tqdm.
- Jak zmienić: `uv add`, model bez zmian.
