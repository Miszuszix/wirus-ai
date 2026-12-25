# Silnik: zasady jako warunki i lista testów

Wyciąg z CLAUDE.md w postaci do kodu. Przy testach zaznaczaj `[x]`, gdy istnieją i przechodzą. Etap 2 kończy się dopiero, gdy zaznaczone są wszystkie. Nowy trudny przypadek dopisz do listy.

## Dopasowanie kolorów

`fits(karta, organ)`: karta wielokolorowa LUB organ wielokolorowy LUB ten sam kolor.

| Stan organu | Wirus wolno, gdy | Szczepionkę wolno, gdy |
|---|---|---|
| sterylny | `fits` | `fits` |
| zarażony | `fits` | `fits` LUB leżący wirus jest wielokolorowy |
| zaszczepiony | `fits` LUB leżąca szczepionka jest wielokolorowa | `fits` |
| uodporniony | nigdy | nigdy |

Wyjątek z leżącą kartą dotyczy tylko znoszenia się kart. Drugi wirus i druga szczepionka zawsze wymagają `fits`.

## Niezmienniki (sprawdzać po każdym ruchu w testach losowych)

- Talia + stos + ręce + ciała = 68 kart, każda dokładnie raz.
- W ciele nie ma dwóch organów tego samego koloru (wielokolorowy to osobny "kolor").
- Na organie leży: nic, 1 wirus, 1 szczepionka albo 2 szczepionki.
- Najwyżej jeden gracz ma 4 zdrowe organy, a wtedy partia jest skończona.
- W trwającej partii gracz na ruchu z niepustą ręką ma co najmniej jeden legalny ruch (odrzucenie).

## Testy

Talia i rozdanie
- [ ] 68 kart w liczbach z CLAUDE.md
- [ ] to samo ziarno daje tę samą partię
- [ ] po 3 karty dla 2-6 graczy, zaczyna losowy

Organy
- [ ] drugi taki sam organ niedozwolony, wielokolorowy obok czterech zwykłych dozwolony
- [ ] organ u przeciwnika tylko przy włączonym przełączniku

Wirusy i szczepionki
- [ ] cała tabela przykładu czerwonego organu z CLAUDE.md
- [ ] organ wielokolorowy przyjmuje każdy kolor, uodparniają go dwie dowolne szczepionki
- [ ] zniszczony organ: 3 karty na stos; zniesienie: 2 karty na stos, organ zostaje
- [ ] uodpornionego nic nie rusza
- [ ] zagranie na własny i na cudzy organ

Przeszczep
- [ ] między dwoma innymi graczami (3+ osób)
- [ ] karty leżące na organie idą razem z nim
- [ ] uodporniony i zamiana dająca duplikat niedozwolone
- [ ] zamiana organów tego samego koloru dozwolona, gdy różnią się stanem
- [ ] daje wygraną innemu graczowi

Złodziej
- [ ] kradnie razem z wirusem lub szczepionką
- [ ] uodporniony i już posiadany kolor niedozwolone

Epidemia
- [ ] przykład z CLAUDE.md: żółty na żółty, wielokolorowy na czerwony
- [ ] tylko rozłożenia z maksymalną liczbą przeniesionych wirusów
- [ ] najwyżej jeden wirus na organ, cel tylko sterylny
- [ ] wirus bez celu zostaje
- [ ] może dać wygraną zagrywającemu
- [ ] dwa wirusy tego samego koloru u mnie (jeden na organie wielokolorowym)

Rękawica
- [ ] wszyscy inni tracą rękę i w następnej turze tylko dobierają 3 karty

Błąd lekarski
- [ ] zamiana całych ciał z uodpornionymi organami, także z pustym ciałem
- [ ] może dać wygraną przeciwnikowi

Tura i talia
- [ ] odrzucenie: 7 podzbiorów przy 3 kartach, brak pasowania
- [ ] terapia bez efektu nie pojawia się na liście ruchów
- [ ] talia kończy się w trakcie dobierania: tasowanie stosu i dobranie reszty
- [ ] wygrana sprawdzana u wszystkich graczy po każdym ruchu, przed dobieraniem

## Wnioski do zapamiętania

- Epidemia to dopasowanie wirusów do organów. Wirusów jest najwyżej 5, więc wystarczy prosta rekurencja: wypisz wszystkie rozłożenia i zostaw te z maksimum.
- Tura po Rękawicy nie wymaga osobnej flagi: gracz z pustą ręką tylko dobiera.
- Pusta talia i pusty stos naraz: przy 2-5 graczach niemożliwe. Na stole leży najwyżej 21 organów + 20 szczepionek + 11 wirusów = 52 karty, a w rękach najwyżej 15, razem 67 < 68. Przy 6 graczach skrajnie nieprawdopodobne. Tymczasowo gracz dobiera tyle, ile jest ("Pytania otwarte" w CLAUDE.md).
