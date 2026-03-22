import chromadb
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import CHROMA_DB_PATH, COLLECTION_NAME


class VectorStore:
    """
    Manages our ChromaDB vector database.
    
    Think of this as a smart filing cabinet:
    - We file away all bank information (store)
    - Later we can ask it a question and it finds
      the most relevant files (search)
    
    Everything is saved locally in the data/chroma_db folder.
    No internet needed after the initial setup.
    """

    def __init__(self):
        # Create the ChromaDB client
        # PersistentClient means data is saved to disk
        # so it survives after you close the program
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

        # Get or create our collection (like a table in a database)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            # cosine similarity measures how similar two vectors are
            # it's the best metric for text search
            metadata={"hnsw:space": "cosine"}
        )

        print(f"  ✓ ChromaDB connected at: {CHROMA_DB_PATH}")
        print(f"  ✓ Collection: {COLLECTION_NAME}")

    def save_chunks(self, embedded_chunks: list):
        """
        Saves all chunks with their embeddings into ChromaDB.
        Each chunk gets a unique ID so we can identify it later.
        """
        if not embedded_chunks:
            print("  ✗ No chunks to save!")
            return

        print(f"  Saving {len(embedded_chunks)} chunks to ChromaDB...")

        # ChromaDB expects separate lists for each field
        ids = []
        texts = []
        embeddings = []
        metadatas = []

        for i, chunk in enumerate(embedded_chunks):
            # Skip chunks that failed to embed
            if not chunk.get("embedding"):
                continue

            # Create a unique ID for this chunk
            # Format: "Ameriabank_credits_0", "Ameriabank_credits_1", etc.
            bank = chunk["metadata"]["bank"].replace(" ", "_")
            topic = chunk["metadata"]["topic"]
            idx = chunk["metadata"]["chunk_index"]
            unique_id = f"{bank}_{topic}_{idx}"

            ids.append(unique_id)
            texts.append(chunk["text"])
            embeddings.append(chunk["embedding"])
            metadatas.append(chunk["metadata"])

        # Save everything to ChromaDB in one batch
        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"  ✓ Successfully saved {len(ids)} chunks to ChromaDB")

    def search(self, query_embedding: list, topic: str = None,
               bank: str = None, n_results: int = 5) -> list:
        """
        Searches the database for chunks most similar to the query.
        
        query_embedding: the question converted to a vector
        topic: optionally filter by topic (credits/deposits/branches)
        bank: optionally filter by bank name
        n_results: how many results to return (5 is a good default)
        
        Returns a list of the most relevant text chunks.
        """

        # Build optional filters
        # This lets us search only within a specific bank or topic
        where_filter = {}
        if topic:
            where_filter["topic"] = topic
        if bank:
            where_filter["bank"] = bank

        # Run the search
        if where_filter:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_filter
            )
        else:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )

        # Extract just the text documents from the results
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        # Combine text with metadata for easy use
        combined = []
        for doc, meta in zip(documents, metadatas):
            combined.append({
                "text": doc,
                "bank": meta.get("bank"),
                "topic": meta.get("topic"),
                "urls": meta.get("urls")
            })

        return combined

    def get_stats(self):
        """
        Prints how many chunks are stored in the database.
        Useful to verify everything was saved correctly.
        """
        count = self.collection.count()
        print(f"  ✓ ChromaDB contains {count} chunks total")
        return count