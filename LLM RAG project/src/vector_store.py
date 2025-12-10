"""
Vector Store Module
Handles storage and retrieval of embeddings using FAISS
"""

import os
import pickle
import numpy as np
from typing import List, Dict, Tuple
import faiss


class VectorStore:
    """FAISS-based vector store for similarity search"""

    def __init__(self, dimension: int = 1536, index_file: str = "faiss_index.pkl"):
        """
        Initialize the vector store

        Args:
            dimension: Dimension of embedding vectors (1536 for OpenAI ada-002)
            index_file: Path to save/load the FAISS index
        """
        self.dimension = dimension
        self.index_file = index_file
        self.index = None
        self.chunks = []
        self.is_initialized = False

    def build_index(self, chunks: List[Dict[str, any]]):
        """
        Build FAISS index from chunks with embeddings

        Args:
            chunks: List of chunk dictionaries containing 'embedding' field
        """
        if not chunks:
            raise ValueError("No chunks provided for indexing")

        print("\nBuilding FAISS index...")

        # Extract embeddings and convert to numpy array
        embeddings = np.array([chunk['embedding'] for chunk in chunks]).astype('float32')

        # Create FAISS index (using L2 distance)
        self.index = faiss.IndexFlatL2(self.dimension)

        # Add vectors to index
        self.index.add(embeddings)

        # Store chunks for retrieval
        self.chunks = chunks
        self.is_initialized = True

        print(f"✓ Built index with {len(chunks)} vectors")

    def save_index(self):
        """Save FAISS index and chunks to disk"""
        if not self.is_initialized:
            raise ValueError("Index not initialized. Build index first.")

        try:
            # Save both index and chunks
            data = {
                'index': faiss.serialize_index(self.index),
                'chunks': self.chunks
            }

            with open(self.index_file, 'wb') as f:
                pickle.dump(data, f)

            print(f"✓ Index saved to {self.index_file}")

        except Exception as e:
            raise RuntimeError(f"Failed to save index: {str(e)}")

    def load_index(self):
        """Load FAISS index and chunks from disk"""
        if not os.path.exists(self.index_file):
            raise FileNotFoundError(f"Index file {self.index_file} not found")

        try:
            with open(self.index_file, 'rb') as f:
                data = pickle.load(f)

            self.index = faiss.deserialize_index(data['index'])
            self.chunks = data['chunks']
            self.is_initialized = True

            print(f"✓ Index loaded from {self.index_file}")
            print(f"✓ Contains {len(self.chunks)} chunks")

        except Exception as e:
            raise RuntimeError(f"Failed to load index: {str(e)}")

    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[Dict, float]]:
        """
        Search for similar chunks using query embedding

        Args:
            query_embedding: Query vector
            k: Number of top results to return

        Returns:
            List of tuples (chunk_dict, distance_score)
        """
        if not self.is_initialized:
            raise ValueError("Index not initialized. Build or load index first.")

        # Convert query to numpy array
        query_vector = np.array([query_embedding]).astype('float32')

        # Search in FAISS index
        distances, indices = self.index.search(query_vector, k)

        # Prepare results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.chunks):
                results.append((self.chunks[idx], float(distance)))

        return results

    def get_total_chunks(self) -> int:
        """Get total number of chunks in the index"""
        return len(self.chunks) if self.is_initialized else 0

    def index_exists(self) -> bool:
        """Check if index file exists on disk"""
        return os.path.exists(self.index_file)


class RetrievalSystem:
    """High-level retrieval system combining embeddings and vector store"""

    def __init__(self, embedding_generator, vector_store):
        """
        Initialize retrieval system

        Args:
            embedding_generator: EmbeddingGenerator instance
            vector_store: VectorStore instance
        """
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store

    def retrieve(self, query: str, k: int = 5) -> List[Dict[str, any]]:
        """
        Retrieve relevant chunks for a query

        Args:
            query: Natural language question
            k: Number of chunks to retrieve

        Returns:
            List of relevant chunks with metadata
        """
        # Generate embedding for query
        query_embedding = self.embedding_generator.generate_embedding(query)

        # Search vector store
        results = self.vector_store.search(query_embedding, k=k)

        # Format results
        retrieved_chunks = []
        for chunk, distance in results:
            retrieved_chunks.append({
                'text': chunk['text'],
                'source_file': chunk['source_file'],
                'chunk_index': chunk['chunk_index'],
                'distance': distance,
                'relevance_score': 1 / (1 + distance)  # Convert distance to relevance score
            })

        return retrieved_chunks

    def retrieve_with_threshold(self, query: str, k: int = 5, threshold: float = 2.0) -> List[Dict[str, any]]:
        """
        Retrieve chunks with a distance threshold filter

        Args:
            query: Natural language question
            k: Number of chunks to retrieve
            threshold: Maximum distance to consider relevant

        Returns:
            List of relevant chunks filtered by threshold
        """
        all_chunks = self.retrieve(query, k=k)

        # Filter by threshold
        filtered_chunks = [chunk for chunk in all_chunks if chunk['distance'] <= threshold]

        return filtered_chunks


def main():
    """Test the vector store"""
    print("=" * 60)
    print("Vector Store Test")
    print("=" * 60)

    # Create sample chunks with embeddings
    sample_chunks = [
        {
            'text': 'This is the first test chunk about Python programming.',
            'source_file': 'test.md',
            'chunk_index': 0,
            'embedding': np.random.rand(1536).tolist()
        },
        {
            'text': 'This is the second test chunk about machine learning.',
            'source_file': 'test.md',
            'chunk_index': 1,
            'embedding': np.random.rand(1536).tolist()
        },
        {
            'text': 'This is the third test chunk about vector databases.',
            'source_file': 'test.md',
            'chunk_index': 2,
            'embedding': np.random.rand(1536).tolist()
        }
    ]

    # Initialize vector store
    store = VectorStore(dimension=1536, index_file="test_index.pkl")

    # Build index
    store.build_index(sample_chunks)

    # Test search
    query_embedding = np.random.rand(1536).tolist()
    results = store.search(query_embedding, k=2)

    print(f"\nSearch results (top 2):")
    for i, (chunk, distance) in enumerate(results, 1):
        print(f"\n{i}. Distance: {distance:.4f}")
        print(f"   Text: {chunk['text'][:50]}...")
        print(f"   Source: {chunk['source_file']}")

    # Save index
    store.save_index()

    # Test loading
    store2 = VectorStore(dimension=1536, index_file="test_index.pkl")
    store2.load_index()

    print(f"\n{'=' * 60}")
    print(f"Index loaded successfully with {store2.get_total_chunks()} chunks")
    print("=" * 60)

    # Cleanup test file
    if os.path.exists("test_index.pkl"):
        os.remove("test_index.pkl")
        print("\n✓ Test cleanup complete")


if __name__ == "__main__":
    main()
