"""
RAG = Retrieval Augmented Generation

This file is responsible for finding the most relevant
bank information based on what the user asked.

How it works:
1. User asks: "What are Ameriabank's deposit rates?"
2. We convert that question into a vector (list of numbers)
3. We search ChromaDB for the chunks with closest meaning
4. We return those chunks as "context" for the LLM to use
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import OpenAI
from ingestion.vector_store import VectorStore
from config.settings import OPENAI_API_KEY


class RAG:
    """
    Retrieval Augmented Generation engine.
    Finds the most relevant bank information for any question.
    """

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.vector_store = VectorStore()
        # Same embedding model we used during ingestion
        self.embedding_model = "text-embedding-3-small"

        print("  ✓ RAG engine initialized")

    def embed_query(self, query: str) -> list:
        """
        Converts the user's question into a vector.
        Same process as embedding chunks — so we can compare them.
        """
        clean_query = query.replace("\n", " ").strip()

        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=clean_query
        )

        return response.data[0].embedding

    def retrieve(self, query: str, n_results: int = 5) -> list:
        """
        Main search function.
        Takes the user's question, finds the most relevant chunks.

        Returns a list of relevant text chunks with their metadata.
        """
        # Convert question to vector
        query_embedding = self.embed_query(query)

        # Search ChromaDB for closest matching chunks
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=n_results
        )

        return results

    def format_context(self, results: list) -> str:
        """
        Takes the list of retrieved chunks and formats them
        into a clean string that we pass to the LLM.

        Each chunk is labeled with its bank and topic
        so the LLM knows exactly where the info comes from.
        """
        if not results:
            return "No relevant information found in the knowledge base."

        context_parts = []

        for i, result in enumerate(results):
            bank = result.get("bank", "Unknown Bank")
            topic = result.get("topic", "Unknown Topic")
            text = result.get("text", "")

            # Format each chunk clearly
            chunk_header = f"[Source {i+1}: {bank} — {topic}]"
            context_parts.append(f"{chunk_header}\n{text}")

        # Join all chunks with a clear separator
        full_context = "\n\n---\n\n".join(context_parts)

        return full_context

    def get_context_for_query(self, query: str) -> str:
        """
        One-stop function:
        Takes a question → returns formatted context string.
        This is what the LLM file will call.
        """
        results = self.retrieve(query)
        context = self.format_context(results)
        return context