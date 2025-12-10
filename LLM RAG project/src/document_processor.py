"""
Document Processor Module
Handles reading and preprocessing documentation files
"""

import os
from typing import List, Dict
from pathlib import Path


class DocumentProcessor:
    """Process and read documentation files from the docs folder"""

    def __init__(self, docs_folder: str = "docs"):
        """
        Initialize the document processor

        Args:
            docs_folder: Path to the folder containing documentation files
        """
        self.docs_folder = docs_folder
        self.supported_extensions = ['.md', '.txt', '.csv']

    def read_documents(self) -> List[Dict[str, str]]:
        """
        Read all supported documents from the docs folder

        Returns:
            List of dictionaries containing file metadata and content
        """
        documents = []

        if not os.path.exists(self.docs_folder):
            raise FileNotFoundError(f"Documentation folder '{self.docs_folder}' not found")

        for file_path in Path(self.docs_folder).rglob('*'):
            if file_path.is_file() and file_path.suffix in self.supported_extensions:
                try:
                    content = self._read_file(str(file_path))
                    documents.append({
                        'file_name': file_path.name,
                        'file_path': str(file_path),
                        'content': content,
                        'file_type': file_path.suffix
                    })
                    print(f"✓ Loaded: {file_path.name}")
                except Exception as e:
                    print(f"✗ Error reading {file_path.name}: {str(e)}")

        return documents

    def _read_file(self, file_path: str) -> str:
        """
        Read content from a file with proper encoding handling

        Args:
            file_path: Path to the file to read

        Returns:
            File content as string
        """
        encodings = ['utf-8', 'latin-1', 'cp1252']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue

        raise ValueError(f"Unable to read file {file_path} with supported encodings")

    def get_document_count(self) -> int:
        """
        Get the total number of supported documents in the folder

        Returns:
            Count of documents
        """
        count = 0
        if os.path.exists(self.docs_folder):
            for file_path in Path(self.docs_folder).rglob('*'):
                if file_path.is_file() and file_path.suffix in self.supported_extensions:
                    count += 1
        return count


class TextChunker:
    """Split documents into overlapping chunks for better context preservation"""

    def __init__(self, chunk_size: int = 450, overlap: int = 75):
        """
        Initialize the text chunker

        Args:
            chunk_size: Target size of each chunk in characters (default: 450)
            overlap: Number of overlapping characters between chunks (default: 75)
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_documents(self, documents: List[Dict[str, str]]) -> List[Dict[str, any]]:
        """
        Split documents into chunks with metadata

        Args:
            documents: List of document dictionaries from DocumentProcessor

        Returns:
            List of chunk dictionaries with text and metadata
        """
        all_chunks = []

        for doc in documents:
            content = doc['content']
            chunks = self._split_text(content)

            for idx, chunk_text in enumerate(chunks):
                chunk = {
                    'text': chunk_text,
                    'source_file': doc['file_name'],
                    'source_path': doc['file_path'],
                    'chunk_index': idx,
                    'file_type': doc['file_type']
                }
                all_chunks.append(chunk)

            print(f"✓ Chunked {doc['file_name']}: {len(chunks)} chunks")

        return all_chunks

    def _split_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        if not text or len(text) == 0:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size

            # If this is not the last chunk, try to break at a sentence or word boundary
            if end < text_length:
                # Look for sentence boundary (. ! ?)
                sentence_breaks = [text.rfind('. ', start, end),
                                 text.rfind('! ', start, end),
                                 text.rfind('? ', start, end),
                                 text.rfind('\n\n', start, end)]

                max_break = max(sentence_breaks)

                if max_break > start + self.chunk_size // 2:
                    end = max_break + 1
                else:
                    # Look for word boundary
                    space_pos = text.rfind(' ', start, end)
                    if space_pos > start + self.chunk_size // 2:
                        end = space_pos

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start position with overlap
            start = end - self.overlap if end < text_length else text_length

        return chunks


def main():
    """Test the document processor and chunker"""
    print("=" * 60)
    print("Document Processor Test")
    print("=" * 60)

    # Initialize processor
    processor = DocumentProcessor(docs_folder="docs")

    # Read documents
    print(f"\nFound {processor.get_document_count()} documents\n")
    documents = processor.read_documents()

    print(f"\nSuccessfully loaded {len(documents)} documents\n")

    # Initialize chunker
    chunker = TextChunker(chunk_size=450, overlap=75)

    # Create chunks
    print("Creating chunks...\n")
    chunks = chunker.chunk_documents(documents)

    print(f"\n{'=' * 60}")
    print(f"Total chunks created: {len(chunks)}")
    print("=" * 60)

    # Display sample chunks
    if chunks:
        print("\nSample chunk:")
        print(f"Source: {chunks[0]['source_file']}")
        print(f"Text: {chunks[0]['text'][:200]}...")


if __name__ == "__main__":
    main()
