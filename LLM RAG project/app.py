"""
Documentation Q&A System - Streamlit App
"""

import os
import sys
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from document_processor import DocumentProcessor, TextChunker
from embeddings import EmbeddingGenerator
from vector_store import VectorStore, RetrievalSystem
from llm_service import LLMService, RAGPipeline


# Page config
st.set_page_config(
    page_title="Documentation Q&A",
    page_icon="📚",
    layout="wide"
)


def initialize_system():
    """Initialize the RAG system"""

    # Check API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("OPENAI_API_KEY not set!")
        st.info("Create a .env file and add: OPENAI_API_KEY=your-key-here")
        st.stop()

    # Initialize components
    embedding_generator = EmbeddingGenerator()
    vector_store = VectorStore(dimension=1536)
    llm_service = LLMService(model="gpt-3.5-turbo")

    # Load or prompt to build index
    if vector_store.index_exists():
        vector_store.load_index()
        st.sidebar.success(f"Index loaded: {vector_store.get_total_chunks()} chunks")
    else:
        st.warning("No index found. Build the index first!")
        if st.button("Build Index Now"):
            build_index(embedding_generator, vector_store)

    # Create RAG pipeline
    retrieval_system = RetrievalSystem(embedding_generator, vector_store)
    rag_pipeline = RAGPipeline(retrieval_system, llm_service)

    return rag_pipeline, vector_store


def build_index(embedding_generator, vector_store):
    """Build the vector index"""

    with st.spinner("Building index..."):
        # Load documents
        processor = DocumentProcessor(docs_folder="docs")
        documents = processor.read_documents()

        if not documents:
            st.error("No documents found in docs/ folder!")
            return

        st.info(f"Found {len(documents)} documents")

        # Chunk documents
        chunker = TextChunker(chunk_size=450, overlap=75)
        chunks = chunker.chunk_documents(documents)
        st.info(f"Created {len(chunks)} chunks")

        # Generate embeddings
        chunks = embedding_generator.embed_chunks(chunks)

        # Build index
        vector_store.build_index(chunks)
        vector_store.save_index()

        st.success(f"Index built! {len(chunks)} chunks from {len(documents)} documents")
        st.rerun()


def main():
    """Main app"""

    st.title("📚 Documentation Q&A System")
    st.write("Ask questions about your documentation")

    # Sidebar
    with st.sidebar:
        st.header("Settings")
        k = st.slider("Number of chunks", 1, 10, 5)

        st.markdown("---")

        # Rebuild option
        if st.button("Rebuild Index"):
            if os.path.exists("faiss_index.pkl"):
                os.remove("faiss_index.pkl")
            if os.path.exists("embeddings_cache.pkl"):
                os.remove("embeddings_cache.pkl")
            st.rerun()

    # Initialize system
    try:
        rag_pipeline, vector_store = initialize_system()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return

    if not vector_store.is_initialized:
        return

    # Query input
    query = st.text_input("Ask a question:", placeholder="e.g., What is the purpose of this service?")

    col1, col2 = st.columns([1, 5])
    with col1:
        search_button = st.button("Ask", type="primary")
    with col2:
        if st.button("Clear"):
            st.rerun()

    # Process query
    if search_button and query:
        with st.spinner("Searching..."):
            result = rag_pipeline.query(query, k=k)

        # Show answer
        st.markdown("### Answer")
        st.write(result['answer'])

        # Show sources
        if result['sources']:
            st.markdown("### Sources")
            for source in result['sources']:
                st.caption(f"📄 {source}")

        # Show retrieved chunks (optional)
        with st.expander(f"View retrieved context ({len(result['chunks'])} chunks)"):
            for i, chunk in enumerate(result['chunks'], 1):
                st.markdown(f"**Chunk {i}** - {chunk['source_file']} (score: {chunk['relevance_score']:.3f})")
                st.text(chunk['text'])
                st.markdown("---")

    # Example questions
    st.markdown("---")
    st.markdown("### Example Questions")

    examples = [
        "What is the purpose of this service?",
        "How do I run this service?",
        "What does the status_code column represent?",
    ]

    cols = st.columns(3)
    for i, example in enumerate(examples):
        with cols[i]:
            if st.button(example, key=f"ex_{i}"):
                st.session_state.query = example
                st.rerun()


if __name__ == "__main__":
    main()
