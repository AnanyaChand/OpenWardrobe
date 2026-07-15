# 👗 OpenWardrobe — AI Personal Stylist Agent

An AI-powered personal stylist agent built with LangChain, LangGraph, RAG, and Streamlit. Upload photos of your clothes, pick an occasion, and the agent automatically creates the best outfit for you!

---

## ✨ Features

- **Photo-based wardrobe** — upload photos of your clothes, Gemini Vision reads each item automatically
- **Occasion-based styling** — pick from college fest, job interview, wedding, casual day, date night, birthday party
- **AI outfit generation** — LangGraph agent picks the best top + bottom + shoes combination
- **Lock any item** — want to wear a specific top or shoes? lock it and the agent builds around it
- **Shopping links** — if a matching item is missing from your wardrobe, get direct links to buy from Myntra and Amazon
- **Customize mode** — keep your top and swap the bottom with AI-ranked alternatives
- **Smart caching** — photos analyzed once and cached locally, no repeated API calls

---

## 🏗️ Architecture

```
User uploads photos → Gemini Vision reads each photo → wardrobe JSON
User picks occasion + vibe → LangChain RAG fetches rules from Pinecone
                                        ↓
                          LangGraph Agent (FashionState)
                          rag_node → locked_item_node → outfit_node
                                        ↓
                               Groq LLM generates outfit
                                        ↓
                          Streamlit UI shows result + shopping links
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| LangChain | RAG pipeline, vision tool node |
| LangGraph | Agent orchestration, state machine |
| Groq (llama-3.3-70b) | Outfit generation, customize suggestions |
| Gemini Vision | Read clothing photos → structured JSON |
| Gemini Embeddings | Convert fashion rules to vectors |
| Pinecone | Vector database for fashion rules |
| Streamlit | Web UI |
| PIL | Image processing |

---

## 📁 Project Structure

```
fashion_agent/
├── agent.py              ← LangGraph brain (FashionState + all nodes)
├── nodes/
│   ├── vision_node.py    ← Gemini Vision reads clothing photos
│   ├── rag_node.py       ← fetches occasion rules from Pinecone
│   ├── outfit_node.py    ← generates outfit using Groq
│   ├── customize_node.py ← suggests alternative bottoms
│   └── tryon_node.py     ← virtual try-on integration
├── rag/
│   └── ingest.py         ← loads fashion rules into Pinecone (run once)
├── data/
│   └── fashion_rules.txt ← colour theory + occasion rules
├── ui/
│   └── app.py            ← Streamlit UI
├── .env                  ← API keys (not uploaded to GitHub)
└── requirements.txt
```

---

## 🚀 How to Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/AnanyaChand/OpenWardrobe.git
cd OpenWardrobe
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up API keys
Create a `.env` file in the `fashion_agent` folder:
```
GROQ_API_KEY=your_groq_key
GOOGLE_API_KEY=your_google_key
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=fashion-stylist
```

### 4. Create Pinecone index
- Go to pinecone.io → create index named `fashion-stylist`
- dimensions: **768**, metric: **cosine**, serverless

### 5. Load fashion rules into Pinecone (run once)
```bash
python rag/ingest.py
```

### 6. Run the app
```bash
streamlit run ui/app.py
```

---

## 🔑 API Keys Needed

| API | Get it from | Free tier |
|---|---|---|
| Groq | console.groq.com | ✅ free |
| Google Gemini | aistudio.google.com | ✅ free |
| Pinecone | pinecone.io | ✅ free (1 index) |

---

## 💡 How It Works

1. **Upload photos** of each clothing item → Gemini Vision identifies color, type, hex code, style
2. **Pick occasion** (wedding, college fest, etc.) → RAG node fetches relevant rules from Pinecone
3. **Agent runs** → LangGraph orchestrates rag_node → locked_item_node → outfit_node
4. **Groq generates** the best outfit combination with score and reason
5. **Lock any item** → agent finds matching pieces from your wardrobe
6. **Missing items** → Myntra and Amazon shopping links shown automatically


