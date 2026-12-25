import os

# Nasze sieci są małe: jeden wątek numpy liczy je najszybciej, a równoległość
# robimy procesami. Musi być ustawione przed pierwszym importem numpy.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
