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
- [x] 68 kart w liczbach z CLAUDE.md
- [x] to samo ziarno daje tę samą partię
- [x] po 3 karty dla 2-6 graczy, zaczyna losowy

Organy
- [x] drugi taki sam organ niedozwolony, wielokolorowy obok czterech zwykłych dozwolony
- [x] organ u przeciwnika tylko przy włączonym przełączniku

Wirusy i szczepionki
- [x] cała tabela przykładu czerwonego organu z CLAUDE.md
- [x] organ wielokolorowy przyjmuje każdy kolor, uodparniają go dwie dowolne szczepionki
- [x] zniszczony organ: 3 karty na stos; zniesienie: 2 karty na stos, organ zostaje
- [x] uodpornionego nic nie rusza
- [x] zagranie na własny i na cudzy organ

Przeszczep
- [x] między dwoma innymi graczami (3+ osób)
- [x] karty leżące na organie idą razem z nim
- [x] uodporniony i zamiana dająca duplikat niedozwolone
- [x] zamiana organów tego samego koloru dozwolona, gdy różnią się stanem
- [x] daje wygraną innemu graczowi

Złodziej
- [x] kradnie razem z wirusem lub szczepionką
- [x] uodporniony i już posiadany kolor niedozwolone

Epidemia
- [x] przykład z CLAUDE.md: żółty na żółty, wielokolorowy na czerwony
- [x] tylko rozłożenia z maksymalną liczbą przeniesionych wirusów
- [x] najwyżej jeden wirus na organ, cel tylko sterylny
- [x] wirus bez celu zostaje
- [x] może dać wygraną zagrywającemu
- [x] dwa wirusy tego samego koloru u mnie (jeden na organie wielokolorowym)

Rękawica
- [x] wszyscy inni tracą rękę i w następnej turze tylko dobierają 3 karty

Błąd lekarski
- [x] zamiana całych ciał z uodpornionymi organami, także z pustym ciałem
- [x] nigdy nie daje wygranej: przed ruchem nikt nie ma 4 zdrowych organów, a ciała tylko zmieniają właściciela (wcześniej było tu błędnie "może dać wygraną")

Tura i talia
- [x] odrzucenie: 7 podzbiorów przy 3 kartach, brak pasowania
- [x] terapia bez efektu nie pojawia się na liście ruchów
- [x] talia kończy się w trakcie dobierania: tasowanie stosu i dobranie reszty
- [x] wygrana sprawdzana u wszystkich graczy po każdym ruchu, przed dobieraniem

## Wnioski do zapamiętania

- Epidemia to dopasowanie wirusów do organów. Wirusów jest najwyżej 5, więc wystarczy prosta rekurencja: wypisz wszystkie rozłożenia i zostaw te z maksimum.
- Tura po Rękawicy nie wymaga osobnej flagi: gracz z pustą ręką tylko dobiera.
- Pusta talia i pusty stos naraz: przy 2-5 graczach niemożliwe. Na stole leży najwyżej 21 organów + 20 szczepionek + 11 wirusów = 52 karty, a w rękach najwyżej 15, razem 67 < 68. Przy 6 graczach skrajnie nieprawdopodobne. Tymczasowo gracz dobiera tyle, ile jest ("Pytania otwarte" w CLAUDE.md).
