# Uczenie: notatki na etap 4 i dalej

Nic tu nie jest jeszcze decyzją. Kodowanie stanu, akcje i nagrodę wybiera Claude na początku etapu 4 i zapisuje w [decyzje.md](decyzje.md).

Priorytet to siła gry 1 na 1. Akcje i stan mają zostawić miejsce na 6 graczy, ale jeśli coś trzeba uprościć, to w części dla 3-6, nie dla 2.

## Do zaprojektowania

- **Lista akcji.** `MaskablePPO` potrzebuje stałej liczby akcji. Rozmiar robią dwie karty:
  - Przeszczep: przy 6 graczach 15 par po 5 x 5 organów, czyli 375 kombinacji.
  - Epidemia: rozłożeń bywa bardzo dużo, nie da się każdego zapisać jako osobnej akcji. Pomysł: wybierać cel dla wirusów po kolei, w kilku krokach, z maską pilnującą maksimum.
- **Stan.** Miejsca na 5 przeciwników, liczeni od gracza na ruchu (następny, kolejny...), puste wyzerowane.
- **Liczenie kart.** Czy sieć dostaje liczniki widzianych kart i jak je zerować po tasowaniu.
- **Nagroda.** Najprościej: wygrana i przegrana. Bez podpowiadania strategii (żadnych punktów za organy czy uodpornienie), chyba że Adrian zdecyduje inaczej.

## Pułapki

- Maska musi pochodzić z listy legalnych ruchów silnika. Test: zbiór akcji z maski = zbiór ruchów z silnika.
- Przeciwnicy grają wewnątrz `step()`. Partia może się skończyć w ich turze i nagroda musi wtedy dotrzeć do agenta.
- Obserwacja nie może zawierać cudzej ręki ani kolejności talii. Test: podmiana ukrytych kart nie zmienia obserwacji.
- Długie partie: potrzebny limit tur, oznaczony jako `truncated`, nie `terminated`.
- Ocena na innych ziarnach niż trening, z losowym graczem zaczynającym.
- Self-play tylko z ostatnią wersją potrafi kręcić się w kółko, stąd pula starszych wersji.

## Gdy trening nie idzie

Sprawdzaj po kolei, zmieniając jedną rzecz naraz:

1. Błąd w środowisku: nagroda, maska, koniec partii w cudzej turze, czyja jest obserwacja.
2. Czy model w ogóle potrafi wygrywać z losowym w krótkim teście.
3. Parametry: długość treningu, learning rate, entropia, wielkość sieci.
4. Curriculum po kartach (prostsza talia na start).

Każde podejście zapisz w dzienniku: ustawienia, ziarno, liczba kroków, czas, wynik. Limity podejść są w CLAUDE.md.

## Ocena wyników

- Punkt odniesienia to 1/n wygranych dla n równych graczy.
- Niepewność odsetka wygranych (95%): ok. ±1,96 * sqrt(p(1-p)/N). Dla p = 50% to ±3,1 pkt proc. przy 1000 partii i ±1 przy 10 000.
- Zawsze podawać liczbę partii obok wyniku.
