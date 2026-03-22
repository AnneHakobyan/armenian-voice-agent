class Chunker:
    """
    Splits long text into smaller overlapping chunks.
    
    Why do we chunk?
    - AI models have a limit on how much text they can process at once
    - Smaller chunks = more precise search results
    - Overlap between chunks = we don't lose meaning at the edges
    
    Example:
    Long text: "ABCDEFGHIJ"
    Chunk size 4, overlap 1:
    Chunk 1: "ABCD"
    Chunk 2: "DEFG"   ← starts 1 character back (overlap)
    Chunk 3: "GHIJ"
    """

    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        """
        chunk_size: how many characters per chunk (500 is a good balance)
        overlap: how many characters to repeat between chunks (50 keeps context)
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text: str) -> list:
        """
        Takes a long string of text.
        Returns a list of smaller strings (chunks).
        """
        chunks = []

        # Start at the beginning of the text
        start = 0

        while start < len(text):
            # Calculate where this chunk ends
            end = start + self.chunk_size

            # Extract this chunk
            chunk = text[start:end]

            # Only keep chunks that have meaningful content
            # (ignore chunks that are just whitespace)
            if chunk.strip():
                chunks.append(chunk.strip())

            # Move forward, but step back by 'overlap' amount
            # This creates the overlap between consecutive chunks
            start = end - self.overlap

        return chunks

    def chunk_document(self, document: dict) -> list:
        """
        Takes one scraped document (one bank + one topic).
        Returns a list of chunk dictionaries, each with:
        - the text chunk
        - metadata: which bank, which topic, which URLs it came from
        
        Metadata is very important — it tells the AI WHERE
        each piece of information came from.
        """
        text = document["content"]
        bank = document["bank"]
        topic = document["topic"]
        urls = document.get("urls", [])

        # Get the raw text chunks
        raw_chunks = self.chunk_text(text)

        # Package each chunk with its metadata
        result = []
        for i, chunk_text in enumerate(raw_chunks):
            chunk = {
                "text": chunk_text,
                "metadata": {
                    "bank": bank,
                    "topic": topic,
                    "urls": str(urls),   # stored as string for ChromaDB compatibility
                    "chunk_index": i,    # which chunk number this is
                    "total_chunks": len(raw_chunks)
                }
            }
            result.append(chunk)

        return result

    def chunk_all_documents(self, documents: list) -> list:
        """
        Takes the full list of scraped documents (all banks, all topics).
        Returns one big flat list of all chunks from all documents.
        """
        all_chunks = []

        for document in documents:
            bank = document["bank"]
            topic = document["topic"]

            chunks = self.chunk_document(document)
            all_chunks.extend(chunks)

            print(f"  ✓ {bank} / {topic}: {len(chunks)} chunks")

        return all_chunks