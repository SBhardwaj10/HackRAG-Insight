"""
LLM Service Module
Handles answer generation using OpenAI's language models
"""

import os
from typing import List, Dict
from openai import OpenAI


class LLMService:
    """Service for generating answers using LLM"""

    def __init__(self, model: str = "gpt-3.5-turbo", temperature: float = 0.7):
        """
        Initialize the LLM service

        Args:
            model: OpenAI model to use (gpt-3.5-turbo or gpt-4)
            temperature: Sampling temperature (0.0 to 1.0)
        """
        self.model = model
        self.temperature = temperature

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = OpenAI(api_key=api_key)

    def generate_answer(self, query: str, context_chunks: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Generate an answer to the query using retrieved context

        Args:
            query: User's natural language question
            context_chunks: List of retrieved chunk dictionaries

        Returns:
            Dictionary containing answer and metadata
        """
        if not context_chunks:
            return {
                'answer': "I couldn't find relevant information in the documentation to answer your question.",
                'sources': [],
                'context_used': False
            }

        # Build context from chunks
        context = self._build_context(context_chunks)

        # Create prompt
        prompt = self._create_prompt(query, context)

        # Call LLM
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that answers questions about project documentation. "
                                 "Provide clear, accurate, and concise answers based only on the given context. "
                                 "If the context doesn't contain enough information to answer the question, "
                                 "say so honestly."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=500
            )

            answer = response.choices[0].message.content

            # Extract source files
            sources = list(set([chunk['source_file'] for chunk in context_chunks]))

            return {
                'answer': answer,
                'sources': sources,
                'context_used': True,
                'num_chunks_used': len(context_chunks)
            }

        except Exception as e:
            return {
                'answer': f"Error generating answer: {str(e)}",
                'sources': [],
                'context_used': False
            }

    def _build_context(self, chunks: List[Dict[str, any]]) -> str:
        """
        Build context string from retrieved chunks

        Args:
            chunks: List of chunk dictionaries

        Returns:
            Formatted context string
        """
        context_parts = []

        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Context {i} - from {chunk['source_file']}]")
            context_parts.append(chunk['text'])
            context_parts.append("")  # Empty line for separation

        return "\n".join(context_parts)

    def _create_prompt(self, query: str, context: str) -> str:
        """
        Create prompt for the LLM

        Args:
            query: User's question
            context: Context from retrieved chunks

        Returns:
            Formatted prompt string
        """
        prompt = f"""Using only the following documentation context, answer the user's question clearly and concisely.

Context:
{context}

Question: {query}

Answer:"""

        return prompt

    def generate_answer_streaming(self, query: str, context_chunks: List[Dict[str, any]]):
        """
        Generate answer with streaming (for real-time display)

        Args:
            query: User's natural language question
            context_chunks: List of retrieved chunk dictionaries

        Yields:
            Chunks of the answer as they are generated
        """
        if not context_chunks:
            yield "I couldn't find relevant information in the documentation to answer your question."
            return

        # Build context from chunks
        context = self._build_context(context_chunks)

        # Create prompt
        prompt = self._create_prompt(query, context)

        # Call LLM with streaming
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that answers questions about project documentation. "
                                 "Provide clear, accurate, and concise answers based only on the given context."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=500,
                stream=True
            )

            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            yield f"Error generating answer: {str(e)}"


class RAGPipeline:
    """Complete RAG pipeline combining retrieval and generation"""

    def __init__(self, retrieval_system, llm_service):
        """
        Initialize RAG pipeline

        Args:
            retrieval_system: RetrievalSystem instance
            llm_service: LLMService instance
        """
        self.retrieval_system = retrieval_system
        self.llm_service = llm_service

    def query(self, question: str, k: int = 5) -> Dict[str, any]:
        """
        Process a user query through the complete RAG pipeline

        Args:
            question: User's natural language question
            k: Number of chunks to retrieve

        Returns:
            Dictionary containing answer, sources, and metadata
        """
        # Step 1: Retrieve relevant chunks
        retrieved_chunks = self.retrieval_system.retrieve(question, k=k)

        if not retrieved_chunks:
            return {
                'question': question,
                'answer': "No relevant information found in the documentation.",
                'sources': [],
                'chunks': []
            }

        # Step 2: Generate answer using LLM
        result = self.llm_service.generate_answer(question, retrieved_chunks)

        # Step 3: Combine results
        return {
            'question': question,
            'answer': result['answer'],
            'sources': result['sources'],
            'chunks': retrieved_chunks,
            'num_chunks_used': result.get('num_chunks_used', 0)
        }

    def query_streaming(self, question: str, k: int = 5):
        """
        Process query with streaming answer generation

        Args:
            question: User's natural language question
            k: Number of chunks to retrieve

        Yields:
            Dictionary with chunks first, then answer chunks as they're generated
        """
        # Retrieve relevant chunks
        retrieved_chunks = self.retrieval_system.retrieve(question, k=k)

        # Yield metadata first
        yield {
            'type': 'metadata',
            'chunks': retrieved_chunks,
            'sources': list(set([chunk['source_file'] for chunk in retrieved_chunks]))
        }

        # Stream answer
        for answer_chunk in self.llm_service.generate_answer_streaming(question, retrieved_chunks):
            yield {
                'type': 'answer',
                'content': answer_chunk
            }


def main():
    """Test the LLM service"""
    print("=" * 60)
    print("LLM Service Test")
    print("=" * 60)

    try:
        # Initialize service
        llm_service = LLMService(model="gpt-3.5-turbo")

        # Create sample context chunks
        sample_chunks = [
            {
                'text': 'The system uses JWT-based authentication for secure access. '
                       'Users must authenticate before submitting queries.',
                'source_file': 'README.md',
                'chunk_index': 0
            },
            {
                'text': 'The /api/query endpoint handles user questions and returns answers. '
                       'It requires authentication via JWT token.',
                'source_file': 'README.md',
                'chunk_index': 5
            }
        ]

        # Test query
        question = "What API is responsible for user authentication?"

        print(f"\nQuestion: {question}\n")
        print("Generating answer...\n")

        result = llm_service.generate_answer(question, sample_chunks)

        print(f"Answer: {result['answer']}\n")
        print(f"Sources: {', '.join(result['sources'])}")
        print(f"Chunks used: {result['num_chunks_used']}")

        print(f"\n{'=' * 60}")
        print("Test completed successfully!")
        print("=" * 60)

    except ValueError as e:
        print(f"\n✗ Error: {str(e)}")
        print("\nPlease set your OPENAI_API_KEY environment variable:")
        print("export OPENAI_API_KEY='your-api-key-here'")


if __name__ == "__main__":
    main()
