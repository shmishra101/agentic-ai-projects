# Support Desk RAG

A question-answering system for IT support tickets, built one step at a time in four notebooks. It finds relevant past tickets, then uses a language model to write an answer that cites them. This approach is called retrieval-augmented generation (RAG).

```
question --> find similar tickets --> add them to the prompt --> answer with ticket IDs
```

## Notebooks

Each notebook includes explanations and saved results from a real run, so you can read them on GitHub without running anything.

| Notebook | What it covers |
|---|---|
| [1. Embeddings](01_embeddings.ipynb) | Turning text into vectors, and searching by meaning |
| [2. Chunking](02_chunking.ipynb) | Splitting long documents, and storing them in a vector database |
| [3. Indexing](03_indexing.ipynb) | Comparing vector, keyword, hybrid, summary, and tree indexes |
| [4. RAG pipeline](04_rag_pipeline.ipynb) | Answering from tickets, refusing when unsure, checking citations, and handling follow-up questions |

## What the results show

- **Hybrid search was the most reliable.** In ten test searches, it put the right ticket first every time. Vector search did so in 8 and keyword search in 7.
- **No similarity cutoff was perfect.** "How do I reset my office door badge?" isn't covered by the tickets, but it scored higher (0.30) than "slow" (0.20), which is.
- **A valid citation doesn't prove an answer is right.** A vague follow-up question found unrelated tickets, and the answer still passed the citation check. Rewriting the question before searching fixed it.

These are small tests with hand-picked questions. They show how the methods differ, not how well they would perform in general.

## Run it

You need Python 3.12 and an [OpenRouter](https://openrouter.ai) API key. From this folder:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your key to .env
jupyter notebook
```

Start with the first notebook, because each one builds on the ideas before it. Ticket text and questions are sent to OpenRouter, which charges a small amount for usage.

## Built with

- **Models:** `openai/text-embedding-3-small` and `openai/gpt-6-luna`, through OpenRouter
- **Libraries:** LangChain, LlamaIndex, Chroma, scikit-learn, and Matplotlib
- **Data:** 20 synthetic support tickets in [`data/synthetic_tickets.json`](data/synthetic_tickets.json)

## Credits

Adapted from the [SupportDesk RAG Workshop](https://github.com/singhsidhukuldeep/SupportDesk-RAG-Workshop-OpenRouter) by [singhsidhukuldeep](https://github.com/singhsidhukuldeep), whose README states an MIT license. The ticket data comes from the workshop. The notebooks are new walkthroughs of its topics, with some code adapted from it.
