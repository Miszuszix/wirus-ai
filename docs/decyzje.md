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

## D1. Tylko obecne biblioteki (2026-12-25, przed etapem 2)

- Decyzja: wykresy z matplotlib, logi treningu do CSV, terminal na zwykłym `print` i `input`.
- Dlaczego: wystarcza do wszystkich pięciu celów i niczego nie trzeba pobierać w nocy.
- Odrzucone możliwości: tensorboard, rich, tqdm.
- Jak zmienić: `uv add`, model bez zmian.
