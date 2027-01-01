# Support Desk RAG

A question-answering system for IT support tickets, built and tested one step at a time in six notebooks. It finds relevant past tickets, then uses a language model to write an answer that cites them. This approach is called retrieval-augmented generation (RAG).

```
question --> find similar tickets --> add them to the prompt --> answer with ticket IDs
```

## Key ideas

```
Once:           documents --> chunking --> embedding --> index
Each question:  question --> search the index --> prompt with the results --> answer
```

| Idea | What it means | Think of it as |
|---|---|---|
| **Embedding** | Turning text into a list of numbers that represents its meaning, so similar texts get similar numbers | A position on a map, where related topics are close together |
| **Chunking** | Splitting long documents into smaller pieces, so a search can return only the relevant part | Dividing a book into sections |
| **Indexing** | Organizing documents ahead of time so they can be searched | The index at the back of a book |
| **Retrieval** | Finding the pieces that best match a question | Looking up the right pages |
| **RAG** | Giving those pieces to a language model, so it answers from them instead of from memory | An open-book exam |
| **Evaluation** | Scoring the system on questions with known answers | Marking an exam with an answer key |
| **Agentic RAG** | Letting the model choose what to look up, using tools, until it can answer | Asking a librarian who can check the catalog and go back for more |

The support tickets are short, so they are embedded whole. The chunking notebook uses a longer help guide.

## Notebooks

Each notebook includes explanations and saved results from a real run, so you can read them on GitHub without running anything.

| Notebook | What it covers |
|---|---|
| [1. Embeddings](01_embeddings.ipynb) | Turning text into vectors, and searching by meaning |
| [2. Chunking](02_chunking.ipynb) | Splitting long documents, and storing them in a vector database |
| [3. Indexing](03_indexing.ipynb) | Comparing vector, keyword, hybrid, summary, and tree indexes |
| [4. RAG pipeline](04_rag_pipeline.ipynb) | Answering from tickets, refusing when unsure, checking citations, and handling follow-up questions |
| [5. Evaluation](05_evaluation.ipynb) | Scoring retrieval with precision and recall, and rating answers with a tested LLM judge |
| [6. Agentic RAG](06_agentic_rag.ipynb) | Building an agent that chooses its own tools, and comparing it with the fixed pipeline |

## What the results show

- **Hybrid search was the most reliable.** In ten test searches, it put the right ticket first every time. Vector search did so in 8 and keyword search in 7.
- **No similarity cutoff was perfect.** "How do I reset my office door badge?" isn't covered by the tickets, but it scored higher (0.30) than "slow" (0.20), which is.
- **A valid citation doesn't prove an answer is right.** A vague follow-up question found unrelated tickets, and the answer still passed the citation check. Rewriting the question before searching fixed it.
- **Scores need context.** Precision averaged 0.56, which looks low. But many questions have only one or two relevant tickets, so even a perfect search could average only 0.64. Recall was 0.90.
- **Low ratings can come from the test set.** The judge rated all 15 answers as supported by the tickets, but only 8 as fully complete. In five of the other seven, the expected answer asked for advice from unrelated tickets.
- **An agent answered more kinds of questions, at a higher cost.** On eight test questions, the agent named exactly the right tickets every time, and the fixed pipeline did so for four. The agent used 2.4 times as many tokens in the saved run, and 3.2 times in another. On ordinary problem questions, both did equally well.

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

## Further reading

Good places to start:

- **Embeddings:** [What are vector embeddings?](https://www.pinecone.io/learn/vector-embeddings/) (Pinecone)
- **Chunking:** [Chunking strategies](https://www.pinecone.io/learn/chunking-strategies/) (Pinecone)
- **Indexing:** [How each index works](https://developers.llamaindex.ai/python/framework/module_guides/indexing/index_guide/) (LlamaIndex)
- **RAG:** [Retrieval](https://docs.langchain.com/oss/python/langchain/retrieval) (LangChain), and the [original RAG paper](https://arxiv.org/abs/2005.11401)
- **Evaluation:** [Evaluation measures](https://www.pinecone.io/learn/offline-evaluation/) (Pinecone), and the [Ragas metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/)
- **Agentic RAG:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic)

Each notebook ends with a longer list for its topic.

## Built with

- **Models:** `openai/text-embedding-3-small` and `openai/gpt-6-luna`, through OpenRouter
- **Libraries:** LangChain, LlamaIndex, Chroma, scikit-learn, and Matplotlib
- **Data:** 20 synthetic support tickets in [`data/synthetic_tickets.json`](data/synthetic_tickets.json), and 15 test questions in [`data/evaluation_queries.json`](data/evaluation_queries.json)

## Credits

Adapted from the [SupportDesk RAG Workshop](https://github.com/singhsidhukuldeep/SupportDesk-RAG-Workshop-OpenRouter) by [singhsidhukuldeep](https://github.com/singhsidhukuldeep), whose README states an MIT license. The tickets and test questions come from the workshop. The notebooks are new walkthroughs of its topics, with some code adapted from it.
