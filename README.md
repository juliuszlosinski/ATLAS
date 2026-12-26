<p align="center">
  <img src="docs/img/atlas_icon.svg" alt="ATLAS" width="180">
</p>

<h1 align="center">ATLAS</h1>
<p align="center"><b>Agents That Learn, Act &amp; Solve</b></p>
<p align="center">Portfolio projektów z modelami językowymi, modelami multimodalnymi i agentami AI.</p>
<p align="center"><a href="https://atlas.juliuszlosinski.com/">Strona projektu</a> · <a href="https://atlas.juliuszlosinski.com/mapa.html">Mapa projektów</a></p>

---

Każdy projekt ATLAS to osobny folder z kodem, testami i instrukcją uruchomienia.

| Projekt | Opis | Technologie | Status |
|---|---|---|---|
| [ATLAS Flashcards](Flashcards/) | Fiszki do nauki z własnych materiałów, generowane lokalnym modelem. Ocena jakości przez LLM-as-judge, wyjaśnienia z RAG, eksport do Anki. | Python, Streamlit, Ollama, Pydantic, RAG | gotowy |
| [ATLAS Scholar](Scholar/) | Agentowy RAG po publikacjach naukowych: ocena fragmentów, ponowne wyszukiwanie, kontrola odpowiedzi, cytaty ze stroną PDF. | Python, LangGraph, Qdrant, BM25, Ollama, Pydantic, Streamlit | gotowy |

![ATLAS Flashcards](docs/img/app_generator.png)

![ATLAS Scholar](docs/img/scholar_app.png)

## Struktura repozytorium

```
ATLAS/
  Flashcards/   projekt 01: generator fiszek (Streamlit + Ollama)
  Scholar/      projekt 02: agentowy RAG (LangGraph + Qdrant + Ollama)
  Toolsmith/    projekt 03: poradnik i architektura (w przygotowaniu)
  docs/         strona GitHub Pages: portfolio i opisy projektów
```

## Autor

Juliusz Łosiński · [github.com/juliuszlosinski](https://github.com/juliuszlosinski)
