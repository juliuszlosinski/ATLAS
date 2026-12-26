<img src="assets/scholar_logo.svg" alt="ATLAS Scholar" width="160" align="right">

# ATLAS: Scholar

Agentowy RAG po publikacjach naukowych w PDF. Odpowiada z cytatami i numerem strony, sam ocenia, czy znalazł
dobre fragmenty, w razie potrzeby szuka ponownie, sprawdza własną odpowiedź, a gdy odpowiedzi w dokumentach
nie ma, mówi to wprost. Działa w całości lokalnie, na modelach w [Ollamie](https://ollama.com).

Strona projektu: <https://atlas.juliuszlosinski.com/scholar.html>

![Aplikacja ATLAS Scholar](../docs/img/scholar_app.png)

## Funkcje

- **Cytaty ze stroną:** numer źródła przy twierdzeniach, a pod odpowiedzią plik i strona PDF.
- **Wyszukiwanie hybrydowe:** BM25 (dokładne słowa) i wektory `bge-m3` (znaczenie), połączone metodą RRF.
- **Ocena fragmentów:** nietrafne fragmenty są odrzucane, zanim trafią do odpowiedzi.
- **Ponowne wyszukiwanie:** gdy nic nie pasuje, agent przepisuje zapytanie i szuka drugi raz.
- **Kontrola odpowiedzi:** mały model porównuje odpowiedź ze źródłami i oznacza niepotwierdzone twierdzenia.
- **Uczciwa odmowa:** pytanie spoza dokumentów kończy się zdaniem „Nie znalazłem odpowiedzi w dokumentach.”

## Uruchomienie

Wymagania: Python 3.11 lub nowszy, Ollama i ok. 10 GB wolnej pamięci RAM. Komendy dla Windows.

```bash
ollama pull qwen2.5:7b
ollama pull qwen2.5:3b
ollama pull bge-m3

python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"

mkdir data\pdf
```

Skopiuj pliki PDF do `data\pdf`, zbuduj indeksy i uruchom aplikację:

```bash
python ingest.py
streamlit run app.py
```

Lokalna baza Qdrant obsługuje jeden program naraz: zamknij aplikację, zanim uruchomisz `graph.py`,
`baseline.py`, `ingest.py` albo `evaluate.py`.

Testy (bez modeli, z atrapami) i styl kodu:

```bash
pytest
ruff check .
```

## Architektura

![Architektura](../docs/img/scholar_architektura.svg)

| Plik | Rola |
|---|---|
| `app.py`, `theme.py` | interfejs Streamlit i jego wygląd |
| `graph.py` | agent w LangGraph: stan, węzły, decyzje i pętle |
| `retriever.py` | wyszukiwanie hybrydowe: BM25, Qdrant i fuzja RRF |
| `ingest.py` | PDF na fragmenty, wektory i indeks BM25 |
| `prompts.py` | prompty i schematy Pydantic |
| `llm.py` | rozmowa z modelami: tekst i JSON zgodny ze schematem |
| `baseline.py` | zwykły RAG do porównania |
| `evaluate.py` | ewaluacja: zwykły RAG kontra agent |
| `config.py` | ścieżki, modele i parametry |

## Graf agenta

![Graf agenta](../docs/img/scholar_graf.svg)

<!-- WYNIKI -->
