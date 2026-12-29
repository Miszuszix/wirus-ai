# Jakie strategie odkrył bot (gra 1 na 1)

Stan na 2026-12-29, etap 10. Sieci znały tylko zasady i dostawały nagrodę wyłącznie za wygraną. Nikt im nie mówił, co jest dobre.

**W jednym zdaniu:** bot nie buduje ciała jak najszybciej, tylko przerzuca karty w poszukiwaniu mocnych terapii, a ciało najchętniej zabiera gotowe przeciwnikowi.

## Skąd są liczby

| Skrót | Sieć | Jak się uczyła |
|---|---|---|
| S1, S2, S3 | `etap9-solo-1` do `3` | od zera, 8,4 mln decyzji, same ze sobą |
| Nowa | `etap9-final`, `step0026411008` | dalszy ciąg S3 z rywalami i łowcami, razem ok. 43 mln decyzji |
| Obecna | `najlepszy.npz`, używana w doradcy | ok. 33 mln decyzji, także z botem regułowym |

- Każda sieć zagrała 5000 partii ze swoją kopią (`scripts/play_style.py`, `scripts/strategy_facts.py`).
- "Ile to daje": ta sama sieć gra ze sobą, ale jednej stronie zabraniamy danego zagrania (`scripts/habit_value.py`, 10 000 partii, błąd ok. ±1 pkt proc.). Wynik poniżej 50% znaczy, że zwyczaj pomaga. Sieć nie uczyła się grać z zakazem, więc wytrenowana do tego straciłaby pewnie mniej.
- Przykłady można obejrzeć ruch po ruchu, zmienia się tylko numer partii:

```bash
uv run python -m wirus.cli.watch models/najlepszy.npz models/najlepszy.npz --seed 1323
```

## 1. Zabierz gotowe ciało Błędem lekarskim

To najważniejsza karta w grze bota.

| | S1 | S2 | S3 | Nowa | Obecna |
|---|---|---|---|---|---|
| wygrywa, gdy zagrał Błąd | 73% | 69% | 76% | 71% | 71% |
| wygrywa, gdy w ogóle go nie miał | 39% | 41% | 37% | 35% | 34% |
| kładzie organ, gdy może, **bez** Błędu na ręce | 56% | 65% | 51% | 45% | 37% |
| kładzie organ, gdy może, **z** Błędem na ręce | 16% | 16% | 10% | 14% | 24% |
| średnio trzyma Błąd (tur) | 3,8 | 3,1 | 3,5 | 4,8 | 6,2 |

- Czeka na dużą różnicę. Gdy przeciwnik ma o 3 zdrowe organy więcej, zagrywa Błąd w 82-91% przypadków, a przy różnicy 1 tylko w 9-16%.
- Ile to daje: z zakazem grania Błędu Nowa wygrywa 28,9%, Obecna 26,7%.
- **Przykład, partia 1323:** gracz 2 do tury 11 nie kładzie niczego. Potem oddaje puste ciało i dostaje trzy zdrowe organy.

## 2. Ulepsz przeciwnikowi ciało, które zaraz zabierzesz

Bot sam szczepi cudze organy, żeby po zamianie dostać je już chronione.

- Gdy Nowa szczepi cudzy organ, w **92%** przypadków trzyma Błąd, a Obecna w 98%. U krócej uczonych sieci to 76%, 46% i 68%.
- Przed 40-43% zamian Nowa i Obecna zaszczepiły wcześniej coś przeciwnikowi.
- Ile to daje: niewiele. Z zakazem wygrywają 49,4% i 49,0%.
- **Przykład, partia 1323:** w turach 5 i 7 gracz 2 dwa razy szczepi niebieski organ przeciwnika, aż do uodpornienia, a w turze 11 go zabiera.

## 3. Przerzucaj karty zamiast kłaść byle co

| | S1 | S2 | S3 | Nowa | Obecna |
|---|---|---|---|---|---|
| odrzucenia wśród ruchów | 36% | 33% | 37% | 43% | 49% |
| kładzie organ w pierwszej turze, gdy może | 84% | 94% | 74% | 72% | 28% |
| organy na stole po 5 swoich turach | 1,8 | 1,9 | 1,7 | 1,5 | 1,0 |

- Ponad połowa odrzuceń to od razu 3 karty.
- Im bliżej wygranej, tym chętniej buduje: mając 3 zdrowe organy, kładzie czwarty w 94-95% przypadków, a przy zerze Nowa w 29%, Obecna w 16%.
- Ile to daje: z zakazem odrzucania w turach, w których da się położyć organ, Nowa wygrywa 46,0%, Obecna 46,7%. Gdy **musi** położyć organ zawsze, kiedy może, 39,4% i 40,6%.
- **Przykład, partia 1323:** w turze 3 gracz 2 wyrzuca organ i wirusa, a zostawia sam Błąd.

## 4. Złodzieja trzymaj na koniec

- Złodziej czeka na ręce średnio 2,0-2,5 tury u S1-S3, 3,6 u Nowej i 4,3 u Obecnej. Zwykłe karty czekają mniej niż jedną.
- Kończy 8-12% wygranych partii. To atak, którego przeciwnik nie widzi.
- Prawie nigdy nie kradnie organów zarażonych (2-4%).
- **Przykład, partia 1323:** gracz 2 bierze Złodziejem czwarty organ i wygrywa w turze 15.

## 5. Rękawicę zagraj od razu

- Nowa zagrywa 99,7% Rękawic, średnio po 0,1 tury. S1-S3 zagrywają 93-97%, Obecna 82%.
- Bez Rękawicy Nowa wygrywa 46,1% (8000 partii).
- To działa jako kontra na Błąd: gdy rywal go miał i Rękawica trafiła, Nowa wygrywała ok. 54%, a gdy nie trafiła, 26%. Trafia jednak tylko w 16% przypadków.
- Trzymanie Rękawicy do chwili, gdy rywal ma Błąd, **nie opłaca się nawet przy podglądaniu jego kart**: 43,8% wygranych. Zajmuje jedno z trzech miejsc na ręce.
- **Przykład, partia 281:** w turze 9 Rękawica wyrzuca przeciwnikowi Błąd z ręki, w turze 21 gracz 2 wygrywa.

## 6. Zniszcz własny zarażony organ

- Zagranie wirusa na siebie wygląda na błąd, ale w 69-90% takich ruchów organ był już zarażony. Drugi wirus go niszczy i zwalnia miejsce na zdrowy w tym samym kolorze.
- W 47-73% takich ruchów bot trzyma Złodzieja, więc może to miejsce od razu zapełnić cudzym organem.
- To rzadkie (ok. 1% ruchów) i niemal nic nie daje: z zakazem 49,8% i 49,1%.
- **Przykład, partia 1039:** w turze 13 gracz 2 niszczy swój zarażony żółty organ i w następnej swojej turze kładzie nowy.

## Porównanie z radami ludzi

| Rada | Co robi bot | Zgadza się? |
|---|---|---|
| Instrukcja: jak najszybciej uodparniaj organy | Nowa i Obecna uodparniają swój organ w ok. 3,5% sytuacji, w których mogą (S2: 8%). Zmuszone do tego wygrywają 47,1% i 48,3% (6000 partii). Szczepionek używają głównie do leczenia (80-86%). | **nie** |
| Adrian: wielokolorowe organy są ważne pod koniec | Przy 0 zdrowych organach Nowa kładzie go w 4% sytuacji, przy 3 zdrowych w 86% (Obecna: 6% i 80%). | **tak** |
| Adrian: szczep cudzy organ, żeby go potem ukraść | Szczepi, ale prawie zawsze pod Błąd, a nie pod Złodzieja. | częściowo |

**Przykład nieuodparniania, partia 412:** w turach 15, 23 i 27 gracz 2 ma szczepionkę, która uodporniłaby organ, ale ją odrzuca. Tę partię wygrywa.

## Czy różne sieci wymyśliły to samo?

Tak. Trzy sieci uczone osobno, od innych losowych ustawień, doszły do tych samych sześciu zwyczajów i różnią się tylko siłą nawyku. Obecna, uczona inaczej, też.

Im dłuższa nauka, tym więcej czekania i odrzucania, a mniej budowania. Nowa przeszła w tę stronę od S3, a Obecna zaszła w tym najdalej, chociaż obie są tak samo mocne.

## Czego to nie dowodzi

- Wszystko jest zmierzone w partiach sieci z sieciami, 1 na 1. Człowiek, który wie, że bot czeka na Błąd, może go ukarać, tak jak Czarek w partii z 28 grudnia.
- "Wygrywa, gdy zagrał Błąd" to nie czysty efekt karty: zagrywa ją wtedy, gdy sytuacja jest dobra. Lepszą miarą jest wynik z zakazem.
- Przyczyny ("żeby dostać je chronione") to moja interpretacja okoliczności. Sieć nie tłumaczy swoich ruchów.

## Słaby punkt: brak pamięci

Sieć widzi stół, swoją rękę i policzone karty, ale nie wie, co przeciwnik robił w poprzednich turach. Nie zauważy, że ktoś od pięciu tur trzyma tę samą kartę albo że to on zaszczepił jej organ, choć u Nowej oznacza to w 92% Błąd na ręce. Przy stole widzi to każdy, więc dodanie takiej pamięci nie byłoby podpowiedzią strategii. Wymaga uczenia od zera.
