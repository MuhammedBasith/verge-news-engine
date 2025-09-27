# News Vector Search Engine

A sophisticated news processing system that transforms news articles into searchable vector embeddings. The system crawls news websites, processes articles, and creates semantic search capabilities using Pinecone's vector database.

## System Architecture

The project is structured into three main components, each handling a specific part of the pipeline:

### 1. Sitemap Parser (`parse_sitemap.py`)

This component serves as the entry point for discovering news articles.

**Key Features:**
- Parses XML sitemaps using the standard sitemap protocol (www.sitemaps.org/schemas/sitemap/0.9)
- Extracts essential URL metadata including:
  - Article URLs
  - Last modification dates
  - Associated image URLs
- Implements article limiting (60 articles) to manage processing load
- Outputs structured data to `output.json` for the scraping phase

**Technical Implementation:**
- Uses `xml.etree.ElementTree` for efficient XML parsing
- Handles multiple XML namespaces (standard sitemap and image extensions)
- Provides fault tolerance for missing optional elements

### 2. News Scraper (`scrape_news.py`)

Transforms the discovered URLs into structured article content.

**Key Features:**
- Uses Firecrawl API for robust web scraping
- Implements structured data extraction using Pydantic models
- Extracts key article components:
  - Title
  - Main content body
  - Publication date and time
  - Meta descriptions
- Provides incremental processing with state preservation

**Technical Decisions:**
- Uses Pydantic for data validation and schema enforcement
- Implements rate limiting (2-second delay between requests)
- Provides fault tolerance with exception handling per article
- Preserves progress through incremental JSON updates

### 3. Vector Processing Engine (`ingest_news.py`)

Processes articles into searchable vector embeddings using Pinecone.

**Key Features:**
- Text chunking for optimal vector representation
- Automatic vector embedding through Pinecone's integrated models
- Batch processing with rate limiting
- Namespace organization for better data management

**Technical Implementation:**
- Text Chunking Strategy:
  - Default chunk size: 300 words
  - Overlap: 50 words (ensures context continuity)
  - Preserves semantic meaning across chunks
- Pinecone Integration:
  - Uses model-powered dense indices
  - Automatic vector generation using llama-text-embed-v2
  - Implements batch processing (90 records per batch)
  - Includes progress tracking and error handling

## Configuration Management

The project uses environment variables for configuration management:

```plaintext
PINECONE_API_KEY    - Authentication for Pinecone services
PINECONE_ENV        - Pinecone environment (e.g., us-east-1)
INDEX_NAME          - Vector index identifier
CHUNK_SIZE          - Words per text chunk
CHUNK_OVERLAP       - Overlap between consecutive chunks
```

**Security Considerations:**
- Sensitive credentials are stored in `.env` (git-ignored)
- Template configuration in `.env.example`
- Runtime validation of required variables

## Data Flow

1. **Discovery Phase**
   - Input: XML sitemaps in `input.txt`
   - Process: XML parsing and URL extraction
   - Output: Structured URL data in `output.json`

2. **Content Acquisition**
   - Input: Structured URLs from `output.json`
   - Process: Web scraping and content extraction
   - Output: Article content in `scraped_news.json`

3. **Vector Processing**
   - Input: Article content from `scraped_news.json`
   - Process: Text chunking and vector embedding
   - Output: Searchable vectors in Pinecone index

## Trade-offs and Considerations

1. **Chunking Strategy**
   - Larger chunks (300 words) preserve more context
   - 50-word overlap balances redundancy and context preservation
   - Trade-off between vector count and semantic accuracy

2. **Rate Limiting**
   - Conservative delays between operations
   - Sacrifices speed for reliability
   - Prevents API rate limit issues

3. **Batch Processing**
   - 90-record batches (below Pinecone's 96 limit)
   - Balance between efficiency and reliability
   - Small inter-batch delays for stability

## Setup and Usage

1. **Environment Setup**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Running the Pipeline**
   ```bash
   # 1. Parse sitemaps
   python parse_sitemap.py
   
   # 2. Scrape articles
   python scrape_news.py
   
   # 3. Process and vectorize
   python ingest_news.py
   ```

## Performance Considerations

- Handles large sitemaps through article limiting
- Implements incremental processing with state preservation
- Uses batch processing for vector operations
- Includes progress tracking and error handling
- Preserves system stability through rate limiting

## Future Improvements

1. **Scalability**
   - Implement parallel processing for scraping
   - Add distributed vector processing
   - Implement queue-based architecture

2. **Resilience**
   - Add retry mechanisms for failed operations
   - Implement checkpoint/resume functionality
   - Add monitoring and alerting

3. **Features**
   - Add support for multiple sitemap formats
   - Implement content deduplication
   - Add support for incremental updates
   - Implement vector search API
