# Pathfinder-IA

## Objective

Pathfinder-AI is a platform designed to support learning and real-world preparation, integrating a dynamic knowledge base and practical challenges. The system uses intelligent agents to search, organize, and present relevant content, as well as propose tests and exercises inspired by platforms like HackerRank to train users.


## Important Notice
This project is a demo version and therefore has limitations regarding scalability, security, and integration with external platforms. Some features are simplified or restricted for demonstration purposes only.
If you wish to use Pathfinder-IA in production or expand its capabilities, further development and adaptation will be required.

For the Retrieval-Augmented Generation (RAG) system, we use Vertex AI, leveraging advanced techniques such as stampling, guardrails, prompt engineering, context management, and fine-tuning. Vertex AI is integrated with the agents SDK to provide robust and flexible agent capabilities.

## Architecture

```mermaid
flowchart TD
    A[User] -->|Interaction| B[Streamlit App]
    B --> C[AI Agent]
    C --> D[Knowledge Base]
    D --> E[Vector Store (Chroma)]
    C --> F[Tests/Challenges]
    F --> G[Feedback & Correction]
    B --> H[Progress Interface]
    D -->|Update| I[Web Scraping/YouTube/Test Platforms]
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
