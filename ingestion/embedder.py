from openai import OpenAI
import sys
import os

# Make sure Python can find our config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import OPENAI_API_KEY


class Embedder:
    """
    Converts text into embeddings (lists of numbers) using OpenAI.
    
    What is an embedding?
    Imagine every piece of text can be placed on a map.
    Texts with similar meaning are placed close together.
    An embedding is the (x, y, z, ...) coordinates on that map.
    
    When a user asks a question, we convert the question
    to coordinates too, then find the closest text chunks.
    That's how we find relevant information!
    """

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        # text-embedding-3-small is cheap, fast, and works great
        # Cost: ~$0.00002 per 1000 tokens (nearly free)
        self.model = "text-embedding-3-small"

    def embed_text(self, text: str) -> list:
        """
        Converts a single piece of text into a list of numbers.
        Returns a list of 1536 floating point numbers.
        """
        # Clean the text — remove newlines which can confuse the model
        clean_text = text.replace("\n", " ").strip()

        # Make sure we're not sending empty text
        if not clean_text:
            return []

        response = self.client.embeddings.create(
            model=self.model,
            input=clean_text
        )

        # Extract the list of numbers from the response
        embedding = response.data[0].embedding
        return embedding

    def embed_chunks(self, chunks: list) -> list:
        """
        Takes a list of chunk dictionaries.
        Adds an 'embedding' key to each one with its vector.
        Returns the same list but with embeddings added.
        
        We process in batches of 100 to be efficient
        and to show progress as it runs.
        """
        total = len(chunks)
        print(f"  Embedding {total} chunks using OpenAI...")
        print(f"  (This will cost approximately $0.001 — nearly free)")

        embedded_chunks = []
        batch_size = 100

        for i, chunk in enumerate(chunks):
            # Add the embedding to the chunk
            chunk["embedding"] = self.embed_text(chunk["text"])
            embedded_chunks.append(chunk)

            # Print progress every 10 chunks
            if (i + 1) % 10 == 0 or (i + 1) == total:
                print(f"  Progress: {i + 1}/{total} chunks embedded")

        print(f"  ✓ All {total} chunks embedded successfully")
        return embedded_chunks