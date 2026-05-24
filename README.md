# 📓 NotebookLM Clone

A LangChain-powered research agent that mimics Google's NotebookLM — collecting web sources on any topic, letting you review and approve them, then generating a summary.

---

## 🎯 What It Does

1. You enter a research topic
2. The agent searches the web autonomously using Tavily
3. You review the sources and choose which to keep (**Human in the Loop**)
4. The agent summarizes the approved sources

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| [LangChain](https://www.langchain.com/) | Agent framework |
| [LangGraph](https://www.langchain.com/langgraph) | Agent execution + memory (Checkpointer) |
| [Tavily](https://tavily.com/) | Web search engine built for AI agents |
| [Google Gemini](https://ai.google.dev/) | LLM (gemini-1.5-flash) |
| [Streamlit](https://streamlit.io/) | UI |

---

## 🚀 Getting Started

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up API keys
Edit `.env`:
```
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

- Get a Gemini key: https://aistudio.google.com/apikey
- Get a Tavily key: https://app.tavily.com

### 3. Run
```bash
streamlit run app.py
```

---

## 🧩 Project Structure

```
LangChainProject/
├── agent.py          # LangChain agent with Tavily tools + memory
├── app.py            # Streamlit UI with HITL flow
├── requirements.txt
├── .env              # API keys (not committed)
└── .gitignore
```

---

## 🔄 Flow

```
User enters topic
      ↓
Agent searches web (multiple queries)
      ↓
Sources displayed → User approves/rejects  ← Human in the Loop
      ↓
Agent summarizes approved sources
```

---

## 📸 Demo

### How electric vehicles work?

| Step 1 — Enter Topic | Step 2 — Review Sources |
|---|---|
| ![Enter topic](images/ev_1.png) | ![Review sources](images/ev_2.png) |

| Step 3 — Approve & Summarize | Step 4 — Final Summary |
|---|---|
| ![Approve sources](images/ev_3.png) | ![Summary](images/ev_4.png) |

---

### What is Bitcoin, how is it created, and what is its role in the global economy?

| Step 1 — Enter Topic | Step 2 — Review Sources |
|---|---|
| ![Enter topic](images/btc_1.png) | ![Review sources](images/btc_2.png) |

| Step 3 — Approve & Summarize | Step 4 — Final Summary |
|---|---|
| ![Approve sources](images/btc_3.png) | ![Summary](images/btc_4.png) |

---

## 📚 Learning Outcomes

- Building a ReAct Agent with LangChain
- Adding memory with LangGraph Checkpointer
- Connecting Tavily as a search tool
- Implementing Human in the Loop (HITL)
- Building a Streamlit UI
