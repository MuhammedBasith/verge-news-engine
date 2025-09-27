import json
from pinecone import Pinecone, ServerlessSpec

# ---------- CONFIG ----------
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get configuration from environment variables
PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
PINECONE_ENV = os.getenv('PINECONE_ENV')
INDEX_NAME = os.getenv('INDEX_NAME')

# Chunking configuration
CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', 300))  # words per chunk
CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', 50))  # words overlap between chunks

# Validate environment variables
if not all([PINECONE_API_KEY, PINECONE_ENV, INDEX_NAME]):
    raise ValueError("Missing required environment variables. Please check your .env file.")

# ---------- LOAD JSON ----------
with open("scraped_news.json", "r", encoding="utf-8") as f:
    articles = json.load(f)

# ---------- FUNCTION TO CHUNK TEXT ----------
def chunk_text(text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

# ---------- INITIALIZE PINECONE ----------
pc = Pinecone(api_key=PINECONE_API_KEY)

# Create model-powered index if it doesn't exist
if not pc.has_index(INDEX_NAME):
    pc.create_index_for_model(
        name=INDEX_NAME,
        cloud="aws",
        region=PINECONE_ENV,
        embed={
            "model": "llama-text-embed-v2",  # Pinecone embedding model
            "field_map": {"text": "chunk_text"}  # field Pinecone will embed
        }
    )
    print(f"Index '{INDEX_NAME}' created successfully.")
else:
    print(f"Index '{INDEX_NAME}' already exists. Skipping creation.")

# Get the index
index = pc.Index(INDEX_NAME)

# ---------- PREPARE RECORDS FOR UPSERT ----------
records = []

for article_id, article in enumerate(articles):
    chunks = chunk_text(article.get("newsBody", article.get("description", "")), CHUNK_SIZE, CHUNK_OVERLAP)
    for chunk_id, chunk in enumerate(chunks):
        record = {
            "_id": f"{article_id}_{chunk_id}",
            "chunk_text": chunk,  # This field will be automatically embedded
            "title": article.get("title", ""),
            "url": article.get("url", ""),
            "published_date": article.get("published_date", ""),
            "chunk_id": chunk_id
        }
        records.append(record)

# ---------- UPSERT TO PINECONE ----------
# Upsert the records in batches to the news namespace
BATCH_SIZE = 90  # Keep below Pinecone's limit of 96
total_records = len(records)
for i in range(0, total_records, BATCH_SIZE):
    batch = records[i:i + BATCH_SIZE]
    print(f"Upserting batch {i//BATCH_SIZE + 1} of {(total_records + BATCH_SIZE - 1)//BATCH_SIZE}")
    index.upsert_records(namespace="news", records=batch)
    # Small delay between batches to prevent rate limiting
    time.sleep(1)

# Wait for the final batch to be indexed
print("Waiting for vectors to be indexed...")
time.sleep(10)

# View stats for the index
stats = index.describe_index_stats()
print(f"Index stats: {stats}")
print(f"Upserted {len(records)} chunks into Pinecone!")
