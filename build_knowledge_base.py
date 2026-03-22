"""
Build Knowledge Base
====================
This script runs the complete pipeline:
1. Load scraped data from data/scraped_data.json
2. Cut it into chunks
3. Convert chunks to embeddings using OpenAI
4. Save everything to ChromaDB

Run this ONCE before starting the agent.
If you re-scrape the banks, run this again to update the knowledge base.
"""

import json
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ingestion.chunker import Chunker
from ingestion.embedder import Embedder
from ingestion.vector_store import VectorStore


def build_knowledge_base():
    print("=" * 60)
    print("  Building Knowledge Base")
    print("=" * 60)

    # -------------------------
    # STEP 1 — Load scraped data
    # -------------------------
    print("\n[Step 1/3] Loading scraped data...")

    scraped_data_path = "data/scraped_data.json"

    # Check if the file exists
    if not os.path.exists(scraped_data_path):
        print(f"  ✗ ERROR: {scraped_data_path} not found!")
        print(f"  Please run: python scraper/run_all.py first")
        return

    with open(scraped_data_path, "r", encoding="utf-8") as f:
        documents = json.load(f)

    print(f"  ✓ Loaded {len(documents)} documents from scraped data")

    # Print a summary of what we loaded
    for doc in documents:
        content_length = len(doc.get("content", ""))
        print(f"    - {doc['bank']} / {doc['topic']}: {content_length} characters")

    # -------------------------
    # STEP 2 — Chunk the text
    # -------------------------
    print("\n[Step 2/3] Chunking text...")

    chunker = Chunker(chunk_size=500, overlap=50)
    all_chunks = chunker.chunk_all_documents(documents)

    print(f"\n  ✓ Total chunks created: {len(all_chunks)}")

    # -------------------------
    # STEP 3 — Embed + Save
    # -------------------------
    print("\n[Step 3/3] Embedding and saving to ChromaDB...")

    embedder = Embedder()
    embedded_chunks = embedder.embed_chunks(all_chunks)

    vector_store = VectorStore()
    vector_store.save_chunks(embedded_chunks)

    # Final stats
    print("\n" + "=" * 60)
    print("  KNOWLEDGE BASE COMPLETE")
    print("=" * 60)
    vector_store.get_stats()
    print("\n  You can now run the agent!")
    print("=" * 60)


if __name__ == "__main__":
    build_knowledge_base()