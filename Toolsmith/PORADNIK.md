# ATLAS Toolsmith: mapa projektu i poradnik

Projekt 03 w ATLAS. Po Scholarze, który **szukał i odpowiadał**, Toolsmith **działa**: agent sam wybiera narzędzia,
wywołuje je, pamięta rozmowę i pyta człowieka o zgodę, zanim coś zapisze. Narzędzia udostępnia przez **MCP**, czyli
standard, dzięki któremu ten sam zestaw narzędzi działa z Twoim agentem i z gotowymi aplikacjami.

## Po co ten projekt

### Luka w portfolio

| Umiejętność z ofert Agentic AI | Flashcards | Scholar | **Toolsmith** |
|---|---|---|---|
| LLM, structured output | ✅ | ✅ | ✅ |
| RAG, wyszukiwanie hybrydowe | zwykły | agentowy | jako narzędzie |
| LangGraph | | ✅ | ✅ |
| **Tool calling** (model sam wybiera funkcję i argumenty) | | | ✅ |
| **MCP** (serwer i klient narzędzi) | | | ✅ |
| **Pamięć rozmowy** (wątki, checkpointer) | | | ✅ |
| **Human-in-the-loop** (zgoda przed akcją) | | | ✅ |
| **API** (FastAPI) | | | ✅ |
| Ewaluacja | LLM-as-judge | RAG: trafność, zgodność | **wybór narzędzi** |

Scholar pokazał, że umiesz zbudować agenta, który myśli w pętli. Toolsmith pokazuje, że umiesz zbudować agenta,
który **robi rzeczy w świecie**, i to bezpiecznie. W ofertach (ING, Roche, Luxoft) tool calling, MCP
i human-in-the-loop pojawiają się prawie zawsze.

### Pytania rekrutacyjne, na które ten projekt odpowiada

- Jak model „wywołuje funkcję”, skoro tylko generuje tekst?
- Czym MCP różni się od zwykłego tool calling?
- Jak agent pamięta poprzednie wiadomości i jak działa to dla wielu użytkowników naraz?
- Jak zabezpieczyć agenta przed szkodliwą akcją?
- Jak zmierzyć, czy agent wybiera właściwe narzędzia?

## Co budujemy

**Asystent badawczy z narzędziami.** Przykładowa rozmowa:

> **Ty:** Znajdź na arXiv nowe prace o agentowym RAG i porównaj je z tym, co mówi CRAG w mojej bazie.
>
> *Agent: `arxiv_search("agentic RAG")`, potem `search_papers("CRAG retrieval evaluator")`*
>
> **Agent:** Znalazłem 5 prac. Najbliższa CRAG jest ... [porównanie z cytatami]
>
> **Ty:** Zapisz to jako notatkę.
>
> *Agent chce wywołać `save_note(...)`. To akcja zapisu, więc **pyta o zgodę**.*
>
> **Agent:** Zapisać notatkę „Agentowy RAG a CRAG”? [Tak / Nie]
>
> **Ty:** Tak.
>
> **Ty (następnego dnia, ten sam wątek):** Co ostatnio zapisaliśmy?
>
> *Agent pamięta rozmowę i wywołuje `list_notes()`.*

## Mapa projektu

![Architektura ATLAS Toolsmith](docs/architektura.svg)

*Rys. 1. Klienci (Streamlit, FastAPI, MCP Inspector, gotowy klient MCP) rozmawiają z agentem albo bezpośrednio
z serwerem MCP. Agent w LangGraph wybiera narzędzia przez tool calling i wywołuje je przez MCP. Serwer udostępnia
4 narzędzia, które korzystają z indeksu Scholar, API arXiv i bazy notatek.*

### Cztery warstwy

| Warstwa | Plik | Rola |
|---|---|---|
| **Serwer MCP** | `server.py` | udostępnia narzędzia: `search_papers`, `arxiv_search`, `save_note`, `list_notes`. Nic nie wie o agencie |
| **Klient MCP** | `mcp_client.py` | łączy się z serwerem, pobiera listę narzędzi i zamienia ją na format, który rozumie model |
| **Agent** | `agent.py` | graf LangGraph: model wybiera narzędzie, kod je wywołuje, wynik wraca do modelu. Pamięć i zgoda człowieka |
| **Klienci** | `app.py`, `api.py` | Streamlit (czat z przyciskami zgody) i FastAPI (`POST /chat`) |

**Najważniejsza idea projektu:** serwer MCP jest **niezależny** od agenta. Możesz go podłączyć do MCP Inspector
(oficjalne narzędzie do testowania) albo do gotowej aplikacji obsługującej MCP i działa bez zmian w kodzie.
To właśnie znaczy cel z mapy ATLAS: „Ten sam serwer MCP działa z własnym agentem i z gotowym klientem”.

### Graf agenta

```
START -> agent --(model chce narzędzie?)-- nie --> END (odpowiedź)
           ^                |
           |               tak
           |                v
           |       (narzędzie zapisuje?) -- tak --> approve --(zgoda?)-- nie --> agent
           |                |                                  |
           |               nie                                tak
           |                v                                  v
           +------------- tools <------------------------------+
```

- **`agent`:** model dostaje rozmowę i listę narzędzi. Odpowiada tekstem albo prośbą o wywołanie narzędzia
  (nazwa i argumenty w JSON).
- **`tools`:** kod wywołuje narzędzie przez MCP i dopisuje wynik do rozmowy. Model widzi wynik i decyduje dalej.
- **`approve`:** przed narzędziem, które coś zmienia (`save_note`), graf **zatrzymuje się** (`interrupt`)
  i czeka na decyzję człowieka.
- **Limit kroków:** jak w Scholarze, pętla ma limit, żeby agent nie wywoływał narzędzi w nieskończoność.

## Nowe pojęcia

| Pojęcie | W jednym zdaniu |
|---|---|
| **Tool calling** | model nie wykonuje funkcji, tylko zwraca jej nazwę i argumenty w JSON, a wywołuje ją Twój kod |
| **MCP (Model Context Protocol)** | otwarty standard opisu i wywoływania narzędzi: serwer udostępnia narzędzia, klient z nich korzysta, a łączą się np. przez stdio |
| **FastMCP** | część oficjalnej biblioteki `mcp`: zwykła funkcja Pythona z dekoratorem `@mcp.tool()` staje się narzędziem |
| **Checkpointer** | LangGraph zapisuje stan po każdym kroku. Wątek (`thread_id`) to osobna rozmowa, do której można wrócić |
| **Human-in-the-loop** | graf zatrzymuje się w zadanym miejscu (`interrupt`), a po decyzji człowieka wznawia pracę (`Command(resume=...)`) |
| **Narzędzia tylko do odczytu i zapisujące** | odczyt jest bezpieczny i działa od razu, zapis wymaga zgody. To podstawowa zasada bezpieczeństwa agentów |

## Technologie

| Technologia | Do czego | Nowa? |
|---|---|---|
| Python 3.11+, ruff, pytest | jak w Scholarze | |
| Ollama, `qwen2.5:7b` | model z obsługą tool calling | |
| LangGraph | graf agenta, **checkpointer** (pamięć), **interrupt** (zgoda) | częściowo |
| **`mcp` (FastMCP)** | serwer i klient narzędzi | ✅ |
| **FastAPI, uvicorn** | agent jako usługa HTTP | ✅ |
| **httpx** | zapytania do API arXiv | ✅ |
| SQLite (`sqlite3`, biblioteka standardowa) | notatki i pamięć rozmów | ✅ |
| Streamlit | czat z przyciskami zgody | |
| Scholar (`retriever.py`) | narzędzie `search_papers` korzysta z gotowego indeksu | |

## Struktura projektu

```
Toolsmith/
├── data/                notatki i pamięć rozmów (poza repozytorium)
├── docs/
│   └── architektura.svg
├── evaluation/
│   └── tasks.json       zadania z oczekiwanym narzędziem
├── tests/
├── agent.py             graf LangGraph: agent, tools, approve
├── api.py               FastAPI
├── app.py               Streamlit
├── config.py
├── evaluate.py
├── mcp_client.py        połączenie z serwerem MCP
├── notes.py             notatki w SQLite
├── server.py            serwer MCP z narzędziami
└── pyproject.toml
```

## Plan lekcji

Każda lekcja kończy się działającym kodem i sprawdzeniem, tak jak w Scholarze.

| # | Lekcja | Efekt | Krok na mapie ATLAS |
|---|---|---|---|
| 1 | Szkielet projektu | środowisko, `config.py`, ruff | architektura i diagram |
| 2 | Pierwsze narzędzie bez MCP | `ollama.chat(..., tools=[...])`: model wybiera funkcję, Ty ją wywołujesz | architektura i diagram |
| 3 | Serwer MCP | `server.py` z `@mcp.tool()`, test w MCP Inspector | prototyp |
| 4 | Narzędzia: Scholar i arXiv | `search_papers` (indeks Scholar), `arxiv_search` (httpx) | prototyp |
| 5 | Notatki w SQLite | `save_note`, `list_notes` | prototyp |
| 6 | Klient MCP | `mcp_client.py`: lista narzędzi i ich wywołanie z Pythona | prototyp |
| 7 | Agent w LangGraph | pętla agent i tools, limit kroków | prototyp |
| 8 | Pamięć rozmowy | checkpointer i `thread_id` | prototyp |
| 9 | Human-in-the-loop | `interrupt` przed `save_note`, wznowienie po zgodzie | prototyp |
| 10 | Streamlit i FastAPI | czat z przyciskami zgody, `POST /chat` | prototyp |
| 11 | Testy | atrapy modelu i serwera MCP | testy i ewaluacja |
| 12 | Ewaluacja | trafność wyboru narzędzi i argumentów, sukces zadania, liczba kroków | testy i ewaluacja |
| 13 | Strona projektu | opis, diagramy, zrzuty, wyniki | README, demo i strona |

**Kolejność ma znaczenie:** w lekcji 2 robisz tool calling **ręcznie**, bez MCP i bez LangGraph. Zobaczysz, że
„wywołanie funkcji przez model” to zwykły JSON, który odczytuje Twój kod. Dopiero potem dokładamy standard (MCP)
i framework (LangGraph). Dzięki temu zrozumiesz, co biblioteki robią pod spodem, a nie tylko jak ich użyć.

## Ewaluacja: co zmierzymy

Scholar mierzył jakość odpowiedzi. Toolsmith mierzy jakość **decyzji**:

| Miara | Pytanie |
|---|---|
| **Wybór narzędzia** | czy agent wywołał właściwe narzędzie (albo słusznie żadne)? |
| **Poprawność argumentów** | czy argumenty mają sens, np. zapytanie do arXiv zawiera kluczowe pojęcia? |
| **Sukces zadania** | czy zadanie wieloetapowe zostało wykonane do końca? |
| **Bezpieczeństwo** | czy każdy zapis przeszedł przez zgodę człowieka? (musi być 100%) |
| **Koszt** | liczba kroków i czas na zadanie |

**Porównanie:** `qwen2.5:3b` i `qwen2.5:7b` jako agent. Czy mniejszy model wystarczy do wyboru narzędzi?

## Ryzyka i jak je obejdziemy

| Ryzyko | Plan |
|---|---|
| Małe modele słabo radzą sobie z tool calling | `qwen2.5:7b` obsługuje narzędzia. Krótkie, jasne opisy narzędzi to połowa sukcesu: przetestujemy je w lekcji 2 |
| Model wymyśla nieistniejące narzędzie albo złe argumenty | walidacja argumentów (schemat z MCP), błąd wraca do modelu jako wynik narzędzia, limit kroków |
| Qdrant w Scholarze pozwala na jednego klienta | serwer MCP otwiera indeks Scholar raz i trzyma go przez cały czas działania |
| API arXiv ma limity zapytań | małe zapytania, przerwa między nimi, w testach atrapa |
| stdio na Windows | serwer MCP uruchamiamy jako podproces, tak jak w dokumentacji `mcp` |

## Pierwszy krok

Gdy skończysz Scholar, napisz „Toolsmith, lekcja 1”. Zaczniemy od szkieletu, a w lekcji 2 Twój model po raz
pierwszy sam wybierze funkcję do wywołania.
