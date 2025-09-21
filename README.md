# Pathfinder-IA

## Objective

Pathfinder-AI is a platform designed to support learning and real-world preparation, integrating a dynamic knowledge base and practical challenges. The system uses intelligent agents to search, organize, and present relevant content, as well as propose tests and exercises inspired by platforms like HackerRank to train users.


## Important Notice
This project is a demo version and therefore has limitations regarding scalability, security, and integration with external platforms. Some features are simplified or restricted for demonstration purposes only.
If you wish to use Pathfinder-IA in production or expand its capabilities, further development and adaptation will be required.

For the Retrieval-Augmented Generation (RAG) system, we use Vertex AI, leveraging advanced techniques such as stampling, guardrails, prompt engineering, context management, and fine-tuning. Vertex AI is integrated with the agents SDK to provide robust and flexible agent capabilities.

## Architecture

```mermaid

flowchart LR
  %% ===== Clusters =====
  subgraph Client[Client]
    U[User]
  end

  subgraph Frontend[Frontend · Streamlit]
    UI[Streamlit App · UI]
    Progress[Progress Interface]
  end

  subgraph Orchestration[Application · Orchestration]
    Agent[AI Agent · RetrievalQA]
    Prompt[Prompt Template]
    Tests[Challenges and Tests]
    Feedback[Feedback and Corrections]
  end

  subgraph RAG[RAG Layer]
    Retriever[Retriever k=3]
    Emb[Embeddings: all-MiniLM-L6-v2]
    Ingest[Ingestion: split clean embed]
  end

  subgraph Data[Data Storage]
    KB[Knowledge Base · Docs]
    VS[(Vector Store · Chroma)]
    Logs[(Logs · SQLite)]
  end

  subgraph External[External Sources]
    Scrape[Web Scraping]
    YT[YouTube]
    TestsSrc[Test Platforms]
  end

  subgraph LLM[LLM Service]
    HF[Hugging Face Endpoint]
    Cfg[(env config py · Token)]
  end

  %% ===== Main flows =====
  U -->|interaction| UI
  UI --> Agent
  UI --> Progress

  Agent --> Prompt
  Agent --> Retriever
  Agent -->|generate answer| HF
  Cfg --> HF

  %% RAG: ingestion and search
  KB --> Ingest
  Ingest --> Emb
  Ingest --> VS
  Retriever -. query .-> VS

  %% Feedback and tests
  Agent <--> Tests
  Scrape --> KB
  YT --> KB
  TestsSrc --> KB
  Feedback --> KB

  %% Observability
  Agent -->|log| Logs
  Progress --> Logs

  %% ===== Styles =====
  classDef comp fill:#eef6ff,stroke:#2b6cb0,stroke-width:1px,color:#1a202c;
  classDef store fill:#f7fafc,stroke:#4a5568,stroke-width:1px,color:#1a202c;
  classDef ext fill:#fffaf0,stroke:#b7791f,stroke-width:1px,color:#1a202c;
  classDef llm fill:#f0fff4,stroke:#2f855a,stroke-width:1px,color:#1a202c;

  class UI,Progress,Agent,Prompt,Tests,Feedback,Retriever,Emb,Ingest comp
  class KB,VS,Logs store
  class Scrape,YT,TestsSrc ext
  class HF,Cfg llm


```

## How to run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the main application:
   ```bash
   streamlit run app_streamlit.py
   ```
3. Access the interface in your browser as instructed by Streamlit.

## Next steps

- Improve the knowledge base with more content available on the internet about relevant topics (web scraping, YouTube integration, etc.).

- Add real test examples used on platforms like HackerRank and others, challenging users and preparing them for real opportunities.

- Implement automatic feedback system and user progress tracking.

- Integrate new data sources and expand the types of available challenges.

---

Feel free to contribute with suggestions, new content, or improvements to the platform!
