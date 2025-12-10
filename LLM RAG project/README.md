# Documentation Q&A System using RAG

A simple chatbot that answers questions about project documentation using Retrieval-Augmented Generation (RAG).

## What does this project do?

Instead of manually searching through multiple documentation files, you can just ask questions in natural language and get answers automatically!

## How it works

1. Reads documentation files from `docs/` folder
2. Splits them into small chunks
3. Converts chunks to embeddings using OpenAI
4. Stores embeddings in FAISS vector database
5. When you ask a question, it finds relevant chunks
6. Sends them to GPT to generate an answer

## Setup

### Requirements
- Python 3.8+
- OpenAI API key

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file and add your API key:
```
OPENAI_API_KEY=your-api-key-here
```

3. Put your documentation files in the `docs/` folder

4. Run the app:
```bash
streamlit run app.py
```

5. Open browser at http://localhost:8501

6. Click "Build Index Now" to index your documents

7. Start asking questions!

## Example Questions

- What is the purpose of this service?
- How do I run this service locally?
- What does the status_code column represent?
- Which API is responsible for user authentication?

## Project Structure

```
├── app.py                    # Main Streamlit app
├── requirements.txt          # Dependencies
├── .env                      # API key (you create this)
├── docs/                     # Put your documentation here
│   ├── README.md
│   ├── HLD.md
│   └── schema.txt
└── src/                      # Source code
    ├── document_processor.py # Reads and chunks documents
    ├── embeddings.py         # Generates embeddings
    ├── vector_store.py       # FAISS vector database
    └── llm_service.py        # OpenAI integration
```

## Technologies Used

- **Streamlit** - Web interface
- **OpenAI** - Embeddings and LLM
- **FAISS** - Vector similarity search
- **Python** - Programming language

## Troubleshooting

**"OPENAI_API_KEY not set"**
- Make sure you created `.env` file with your API key

**"No documents found"**
- Check that you have files in the `docs/` folder

**Slow performance**
- First time is slower (generating embeddings)
- After that, it's cached and faster

## Windows Users

1. Install Python from python.org
2. Open Command Prompt in project folder
3. Create virtual environment:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
5. Create `.env` file with API key
6. Run:
   ```cmd
   streamlit run app.py
   ```

## Notes

- Embeddings are cached in `embeddings_cache.pkl`
- Vector index is saved in `faiss_index.pkl`
- You only need to rebuild index when you add new documents

## License

Free to use for educational purposes.
