"""Doradca przy stole: wpisujesz ruchy, dostajesz najlepszy ruch i szanse.

Użycie: uv run python -m wirus.cli.advise

Skróty kart: rodzaj i kolor, np. oc = organ czerwony, wz = wirus zielony,
sn = szczepionka niebieska, oy = organ żółty, sw = szczepionka wielokolorowa.
Terapie: prz, zlo, epi, rek, bla. Zakryte odrzucenie innego gracza: "- 2".
W każdej chwili: cofnij, stol, pomoc, q.
"""

import argparse
import pickle
from pathlib import Path

from wirus.cli.common import Quit, ask, default_model, require_model
from wirus.cli.text import (
    STATS_LEGEND, body_text, explain_best, hand_text, move_text, place_text, stats_table,
)  # fmt: skip
from wirus.engine.cards import (
    CARD_NAMES, COLOR_NAMES, EPIDEMIC, GLOVE, MEDICAL_ERROR, THERAPY, THIEF, TRANSPLANT,
    kind_of, organ_card, vaccine_card, virus_card,
)  # fmt: skip
from wirus.engine.moves import DRAW, PLAY_EPIDEMIC, PLAY_TRANSPLANT, Move
from wirus.engine.tracker import TableError, TableTracker
from wirus.rl.advisor import NETWORK_SAYS_YES, Advisor, clearly_worse

SAVE_PATH = Path("runs/doradca/ostatnia-partia.pkl")
COLOR_LETTERS = "cznyw"  # czerwony, zielony, niebieski, żółty, wielokolorowy
CARD_CODES = {
    "prz": TRANSPLANT, "zlo": THIEF, "epi": EPIDEMIC, "rek": GLOVE, "bla": MEDICAL_ERROR,
}  # fmt: skip
for number, letter in enumerate(COLOR_LETTERS):
    CARD_CODES["o" + letter] = organ_card(number)
    CARD_CODES["w" + letter] = virus_card(number)
    CARD_CODES["s" + letter] = vaccine_card(number)
CODE_OF_CARD = {card: code for code, card in CARD_CODES.items()}

HELP = """
Karty wpisuje się skrótami: pierwsza litera to rodzaj, druga to kolor.
  rodzaj: o = organ, w = wirus, s = szczepionka
  kolor:  c = czerwony, z = zielony, n = niebieski, y = żółty, w = wielokolorowy
  np. oc = organ czerwony, wz = wirus zielony, sw = szczepionka wielokolorowa
  terapie: prz = Przeszczep, zlo = Złodziej, epi = Epidemia, rek = Rękawica, bla = Błąd lekarski
Ruch innego gracza: skrót zagranej karty albo "- 2", gdy odrzucił 2 zakryte karty.
  Jeśli celów jest kilka, program wypisze je z numerami.
Twój ruch: numer z tabeli, sam Enter to ruch nr 1, "wszystkie" pokazuje resztę ruchów.
  Własną terapię bez żadnego efektu wpisz jako odrzucenie tej karty.
W każdej chwili: cofnij = cofa ostatni ruch, stol = pokazuje stół, pomoc, q = koniec.
"""


class Undo(Exception):
    """Użytkownik chce cofnąć ostatni zapisany ruch."""


class Session:
    """Rozmowa z użytkownikiem o jednej partii."""

    def __init__(self, evaluate, names, tracker, save_path=None):
        self.evaluate = evaluate  # funkcja: widok gracza -> lista MoveStats
        self.names = names
        self.tracker = tracker
        self.save_path = save_path
        self.history = []  # poprzednie stany stołu, do cofania
        self.turn_started = False  # czy w tej turze coś już wpisano
        self.cached_stats = {}  # policzone oceny: po cofnięciu nie liczymy drugi raz

    # --- Pytania ---

    def ask(self, question):
        """Pytanie, przy którym zawsze działają: cofnij, stol, pomoc i q."""
        while True:
            answer = ask(question)
            if answer == "cofnij":
                raise Undo
            if answer in ("stol", "stół"):
                self.show_table()
            elif answer == "pomoc":
                print(HELP)
            else:
                return answer

    def ask_option(self, title, labels):
        """Wybór z numerowanej listy. Jedyna możliwość wybiera się sama."""
        if len(labels) == 1:
            print(f"  {title} {labels[0]}")
            return 0
        print(f"  {title}")
        for number, label in enumerate(labels, start=1):
            print(f"    {number}. {label}")
        while True:
            answer = self.ask(f"  Numer 1-{len(labels)}: ")
            if answer.isascii() and answer.isdigit() and 1 <= int(answer) <= len(labels):
                return int(answer) - 1
            print("  Nie ma takiego numeru.")

    # --- Przebieg partii ---

    def run(self):
        while True:
            try:
                if self.tracker.winner is not None:
                    self.show_table()
                    print(f"\nKoniec partii, wygrywa: {self.names[self.tracker.winner]}.")
                    self.turn_started = False
                    if self.ask('Enter kończy, "cofnij" poprawia ostatni ruch: ') == "":
                        return
                    continue
                before = self.tracker.copy()
                self.one_turn()
                self.history.append(before)
                self.save()
            except KeyboardInterrupt:
                # Ctrl+C w trakcie liczenia: stół się nie zmienił, pytamy dalej.
                self.ask("\n  Przerwane. Enter = wróć do partii, q = koniec: ")
            except Undo:
                if self.turn_started:
                    print("  Wpisz tę turę od nowa.")
                elif self.history:
                    self.tracker = self.history.pop()
                    # Tura po Rękawicy zapisuje się sama, więc cofamy się jeszcze
                    # dalej, do ruchu, który ktoś naprawdę wpisał.
                    while self.history and self.is_automatic():
                        self.tracker = self.history.pop()
                    print("  Cofnięte.")
                    self.save()
                else:
                    print("  Nie ma czego cofać.")

    def save(self):
        """Zapisuje partię po każdej turze, żeby dało się do niej wrócić."""
        if self.save_path is not None:
            self.save_path.parent.mkdir(parents=True, exist_ok=True)
            self.save_path.write_bytes(pickle.dumps((self.names, self.tracker, self.history)))

    def is_automatic(self):
        """Czy gracz na ruchu tylko dobiera karty i nie ma o co pytać."""
        player = self.tracker.current
        return player != self.tracker.me and self.tracker.hand_sizes[player] == 0

    def one_turn(self):
        self.turn_started = False
        player = self.tracker.current
        if player == self.tracker.me:
            self.my_turn()
        elif self.is_automatic():
            print(f"\n{self.names[player]} ma pustą rękę i tylko dobiera karty.")
            self.tracker.play(Move(DRAW, ()))
        else:
            self.other_turn(player)

    def show_table(self):
        tracker = self.tracker
        print(f"\n  Talia: {tracker.deck_size}, stos odrzuconych: {tracker.discard_size}")
        for name, body in zip(self.names, tracker.bodies):
            print(f"  {name}: {body_text(body)}")
        print(f"  Twoja ręka: {hand_text(tracker.hand)}")

    # --- Mój ruch ---

    def my_turn(self):
        print("\n=== TWÓJ RUCH ===")
        self.show_table()
        view = self.tracker.view()
        moves = view.legal_moves()
        if len(moves) == 1:
            print("  Jedyny możliwy ruch: " + move_text(moves[0], self.names))
            self.finish_my_move(moves[0])
            return
        known = (view.known_discards, view.public_discards)
        key = repr((view.bodies, view.hand, known, view.deck_size, view.hand_sizes))
        if key not in self.cached_stats:
            print("  Liczę symulacje...")
            self.cached_stats[key] = self.evaluate(view)
        stats = self.cached_stats[key]
        print(f"\n  NAJLEPSZY RUCH: {move_text(stats[0].move, self.names)}")
        print(stats_table(stats, self.names, limit=6))
        print(explain_best(stats, self.names, clearly_worse, NETWORK_SAYS_YES))
        print(STATS_LEGEND)
        move = self.ask_my_move(stats)
        self.turn_started = True
        self.finish_my_move(move)

    def ask_my_move(self, stats):
        while True:
            answer = self.ask("Co zagrałeś? (Enter = nr 1, numer, wszystkie): ")
            if answer == "":
                return stats[0].move
            if answer == "wszystkie":
                print(stats_table(stats, self.names))
            elif answer.isascii() and answer.isdigit() and 1 <= int(answer) <= len(stats):
                return stats[int(answer) - 1].move
            else:
                print(f'  Wpisz numer od 1 do {len(stats)}, Enter albo "wszystkie".')

    def finish_my_move(self, move):
        """Pyta o dobrane karty i zapisuje mój ruch."""
        count, wins = self.tracker.preview(move)
        while True:
            # Ruch kończący partię: już się nie dobiera.
            cards = [] if wins else self.ask_cards(f"Dobrane karty ({count}): ", count)
            try:
                self.tracker.play(move, cards)
                return
            except TableError as error:
                print(f"  {error}")

    def ask_cards(self, question, count):
        while True:
            cards = parse_cards(self.ask(question))
            if cards is None:
                print('  Nie znam takiej karty. Przykład: "oc wz prz", więcej po wpisaniu pomoc.')
            elif len(cards) != count:
                print(f"  Potrzebne karty: {count}, podane: {len(cards)}.")
            else:
                return cards

    # --- Ruch innego gracza ---

    def other_turn(self, player):
        name = self.names[player]
        print(f"\n=== {name} ===")
        while True:
            answer = self.ask(f"Co zrobił(a) {name}? (skrót karty albo - ile odrzuca): ")
            try:
                if answer.startswith("-"):
                    count = answer[1:].strip()
                    if count not in ("1", "2", "3"):
                        raise TableError('Odrzucenie wpisz jako "- 1", "- 2" albo "- 3"')
                    self.tracker.discard_hidden(int(count))
                else:
                    self.other_card(answer)
                return
            except TableError as error:
                print(f"  {error}")

    def other_card(self, answer):
        cards = parse_cards(answer)
        if cards is None or len(cards) != 1:
            raise TableError('Wpisz jedną kartę, np. "wc", albo odrzucenie, np. "- 2"')
        card = cards[0]
        moves = self.tracker.plays_with_card(card)
        if not moves:
            if kind_of(card) != THERAPY:
                raise TableError(f"{CARD_NAMES[card]}: tej karty nie ma teraz gdzie zagrać")
            self.tracker.play_without_effect(card)
            print("  Terapia bez efektu, karta idzie na stos.")
            return
        if self.tracker.view().unknown_counts()[card] < 1:
            raise TableError(f"{CARD_NAMES[card]}: widzisz już wszystkie takie karty")
        self.turn_started = True
        if self.tracker.can_have_no_effect(card):
            # Np. zamiana dwóch pustych ciał: karta zeszła, a stół jest ten sam.
            labels = ["zmieniła coś na stole", "nic nie zmieniła (zamiana identycznych)"]
            if self.ask_option(f"{CARD_NAMES[card]}:", labels) == 1:
                self.tracker.play_without_effect(card)
                return
        self.tracker.play(self.choose_move(moves))

    def choose_move(self, moves):
        """Zawęża listę ruchów pytaniami o kolejne cele."""
        choices = [(self.target_labels(move), move) for move in moves]
        step = 0
        while len(choices) > 1:
            labels = []
            for parts, _ in choices:
                if parts[step] not in labels:
                    labels.append(parts[step])
            picked = labels[self.ask_option("Cel:" if step == 0 else "Dalej:", labels)]
            choices = [choice for choice in choices if choice[0][step] == picked]
            step += 1
        print("  Zapisuję: " + move_text(choices[0][1], self.names))
        return choices[0][1]

    def target_labels(self, move):
        """Opis celów ruchu, po jednym napisie na każde pytanie."""
        if move.kind == PLAY_TRANSPLANT:
            return [place_text(self.names[p], c) for p, c in move.targets]
        if move.kind == PLAY_EPIDEMIC:
            # Pytamy po kolei o każdy zarażony organ zagrywającego.
            goals = {own: (p, c) for own, p, c in move.targets}
            labels = []
            for own, lying in enumerate(self.tracker.bodies[self.tracker.current]):
                if lying is None or len(lying) != 1 or lying[0] not in CARD_VIRUSES:
                    continue
                start = f"{CARD_NAMES[lying[0]]} z organu {COLOR_NAMES[own]}: "
                if own in goals:
                    p, c = goals[own]
                    labels.append(start + f"na {place_text(self.names[p], c)}")
                else:
                    labels.append(start + "zostaje")
            return labels
        return [move_text(move, self.names)]


CARD_VIRUSES = [virus_card(color) for color in range(5)]


def parse_cards(text):
    """Zamienia "oc wz prz" na numery kart. None, gdy coś jest niezrozumiałe."""
    # ż na końcu skrótu to żółty, a polskie litery w terapiach upraszczamy.
    for polish, plain in ((",", " "), ("ż", "y"), ("ł", "l"), ("ę", "e"), ("ą", "a")):
        text = text.replace(polish, plain)
    words = text.split()
    cards = []
    for word in words:
        if word not in CARD_CODES:
            return None
        cards.append(CARD_CODES[word])
    return cards


def ask_setup():
    """Pyta o graczy i karty na start. Zwraca nazwy i TableTracker."""
    while True:
        answer = ask("Ilu graczy (2-6)? ")
        if answer in ("2", "3", "4", "5", "6"):
            num_players = int(answer)
            break
        print("  Wpisz liczbę od 2 do 6.")
    print("Podaj innych graczy w kolejności tur, zaczynając od osoby po Tobie.")
    names = ["Ty"]
    for number in range(2, num_players + 1):
        name = ask(f"  Imię gracza {number} (Enter = Gracz {number}): ")
        name = name.capitalize() if name else f"Gracz {number}"
        if name in names:
            name = f"{name} {number}"
        names.append(name)
    print("Kto zaczyna? " + ", ".join(f"{i + 1} = {name}" for i, name in enumerate(names)))
    while True:
        answer = ask(f"  Numer 1-{num_players}: ")
        if answer.isascii() and answer.isdigit() and 1 <= int(answer) <= num_players:
            first = int(answer) - 1
            break
        print("  Nie ma takiego numeru.")
    while True:
        cards = parse_cards(ask("Twoje 3 karty (np. oc wz prz): "))
        if cards is None or len(cards) != 3:
            print("  Potrzebne są 3 skróty kart, np. oc wz prz.")
            continue
        try:
            return names, TableTracker(num_players, 0, cards, first)
        except TableError as error:
            print(f"  {error}")


def main():
    parser = argparse.ArgumentParser(description="Doradca przy stole")
    parser.add_argument("--model", help="plik modelu .npz (domyślnie wg liczby graczy)")
    parser.add_argument("--seconds", type=float, default=8, help="czas liczenia jednego ruchu")
    parser.add_argument("--processes", type=int, default=6)
    parser.add_argument("--resume", action="store_true", help="wróć do ostatniej partii")
    args = parser.parse_args()
    if args.resume and not SAVE_PATH.is_file():
        parser.error("nie ma zapisanej partii")

    print(HELP)
    try:
        history = []
        if args.resume:
            # Plik zapisał ten sam program, więc można mu ufać.
            names, tracker, history = pickle.loads(SAVE_PATH.read_bytes())
        else:
            names, tracker = ask_setup()
        # Model zależy od liczby graczy, więc doradca startuje dopiero teraz.
        model = require_model(args.model or default_model(tracker.num_players))
        with Advisor(model, args.processes) as advisor:
            session = Session(
                lambda view: advisor.evaluate(view, args.seconds), names, tracker, SAVE_PATH
            )
            session.history = history
            session.run()
    except Quit:
        print("\nKoniec. Do partii wrócisz przez: --resume")


if __name__ == "__main__":
    main()
