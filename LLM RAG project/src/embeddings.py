"""
Embedding Generation Module
Handles conversion of text to vector embeddings using OpenAI API
"""

import os
import pickle
import hashlib
from typing import List, Dict
import openai
from openai import OpenAI


class EmbeddingGenerator:
    """Generate embeddings using OpenAI's embedding models"""

    def __init__(self, model: str = "text-embedding-ada-002", cache_file: str = "embeddings_cache.pkl"):
        """
        Initialize the embedding generator

        Args:
            model: OpenAI embedding model name
            cache_file: Path to cache file for storing embeddings
        """
        self.model = model
        self.cache_file = cache_file
        self.cache = self._load_cache()

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = OpenAI(api_key=api_key)

    def _load_cache(self) -> Dict:
        """Load embedding cache from disk"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                print(f"Warning: Could not load cache: {str(e)}")
                return {}
        return {}

    def _save_cache(self):
        """Save embedding cache to disk"""
        try:
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.cache, f)
        except Exception as e:
            print(f"Warning: Could not save cache: {str(e)}")

    def _get_text_hash(self, text: str) -> str:
        """Generate hash for text to use as cache key"""
        return hashlib.sha256(text.encode()).hexdigest()

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Input text to embed

        Returns:
            List of floats representing the embedding vector
        """
        if not text or len(text.strip()) == 0:
            raise ValueError("Text cannot be empty")

        # Check cache first
        text_hash = self._get_text_hash(text)
        if text_hash in self.cache:
            return self.cache[text_hash]

        # Generate embedding using OpenAI API
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            embedding = response.data[0].embedding

            # Cache the result
            self.cache[text_hash] = embedding
            self._save_cache()

            return embedding

        except Exception as e:
            raise RuntimeError(f"Failed to generate embedding: {str(e)}")

    def generate_embeddings_batch(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        Generate embeddings for multiple texts with batching

        Args:
            texts: List of input texts
            batch_size: Number of texts to process per API call

        Returns:
            List of embedding vectors
        """
        embeddings = []
        total = len(texts)

        for i in range(0, total, batch_size):
            batch = texts[i:i + batch_size]
            batch_embeddings = []

            for text in batch:
                try:
                    embedding = self.generate_embedding(text)
                    batch_embeddings.append(embedding)
                except Exception as e:
                    print(f"Error embedding text: {str(e)}")
                    # Use zero vector as fallback
                    batch_embeddings.append([0.0] * 1536)

            embeddings.extend(batch_embeddings)

            print(f"✓ Processed {min(i + batch_size, total)}/{total} embeddings")

        return embeddings

    def embed_chunks(self, chunks: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Generate embeddings for document chunks

        Args:
            chunks: List of chunk dictionaries with 'text' field

        Returns:
            Chunks with added 'embedding' field
        """
        print("\nGenerating embeddings...")

        texts = [chunk['text'] for chunk in chunks]
        embeddings = self.generate_embeddings_batch(texts)

        for chunk, embedding in zip(chunks, embeddings):
            chunk['embedding'] = embedding

        print(f"✓ Generated {len(embeddings)} embeddings")

        return chunks

    def get_cache_size(self) -> int:
        """Get number of cached embeddings"""
        return len(self.cache)

    def clear_cache(self):
        """Clear the embedding cache"""
        self.cache = {}
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
        print("✓ Cache cleared")


def main():
    """Test the embedding generator"""
    print("=" * 60)
    print("Embedding Generator Test")
    print("=" * 60)

    try:
        # Initialize generator
        generator = EmbeddingGenerator()

        # Test single embedding
        test_text = "This is a test sentence for embedding generation."
        print(f"\nGenerating embedding for: '{test_text}'")

        embedding = generator.generate_embedding(test_text)
        print(f"✓ Embedding dimension: {len(embedding)}")
        print(f"✓ First 5 values: {embedding[:5]}")

        # Test batch embeddings
        test_texts = [
            "What is the purpose of this service?",
            "How do I run this locally?",
            "What does the status_code column mean?"
        ]

        print(f"\nGenerating embeddings for {len(test_texts)} texts...")
        embeddings = generator.generate_embeddings_batch(test_texts)
        print(f"✓ Generated {len(embeddings)} embeddings")

        print(f"\n{'=' * 60}")
        print(f"Cache size: {generator.get_cache_size()} entries")
        print("=" * 60)

    except ValueError as e:
        print(f"\n✗ Error: {str(e)}")
        print("\nPlease set your OPENAI_API_KEY environment variable:")
        print("export OPENAI_API_KEY='your-api-key-here'")


if __name__ == "__main__":
    main()
