# Module 8: Document Q&A Hackathon Guide

## Overview

`08_hackathon.py` is an interactive document Q&A system that combines:
- **Docling**: For parsing various document formats (PDF, DOCX, TXT, MD, HTML, PPTX)
- **llama.cpp**: For AI-powered question answering
- **RAG-like approach**: Retrieval-Augmented Generation for context-aware responses

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `llama-cpp-python`: For running local LLMs
- `docling`: For document parsing

### 2. Download a Model

Make sure you have a GGUF model in the `models/` directory. See the main README for download instructions.

## Quick Start

### Basic Usage

```bash
python 08_hackathon.py
```

### Commands

Once the program is running, you can use these commands:

| Command | Description | Example |
|---------|-------------|---------|
| `load <directory>` | Load all documents from a directory | `load sample_documents` |
| `list` | Show all loaded documents | `list` |
| `ask <question>` | Ask a question about the documents | `ask What is Python?` |
| `help` | Show help message | `help` |
| `exit` | Exit the program | `exit` |

### Interactive Mode

You can also just type a question directly (without the `ask` prefix) if documents are already loaded:

```
🔍 > What are the main features of Python?
```

## Example Session

```
=======================================================================
  Module 8: Document Q&A with Docling
=======================================================================

🔧 Initializing Document Q&A System...
✅ System initialized!

=======================================================================
  Document Q&A Interface
=======================================================================

Commands:
  load <directory>  - Load documents from a directory
  list              - List loaded documents
  ask <question>    - Ask a question about the documents
  exit              - Exit the program
=======================================================================

🔍 > load sample_documents

📂 Loading documents from: sample_documents
   📄 Processing: python_basics.txt...
      ✅ Loaded (3542 chars)
   📄 Processing: machine_learning.txt...
      ✅ Loaded (5241 chars)
   📄 Processing: web_development.txt...
      ✅ Loaded (8934 chars)

✅ Successfully loaded 3 document(s)

📚 Loaded Documents:
=======================================================================
   1. python_basics.txt
      📊 3,542 characters, ~542 words
   2. machine_learning.txt
      📊 5,241 characters, ~782 words
   3. web_development.txt
      📊 8,934 characters, ~1,324 words
=======================================================================

🔍 > What is Python used for?

💭 Question: What is Python used for?
=======================================================================
🤖 Answer: Python is used for many purposes including:
- Web Development (Django, Flask)
- Data Science and Machine Learning (NumPy, Pandas, Scikit-learn)
- Automation and Scripting
- Artificial Intelligence
- Scientific Computing
- Game Development
- Desktop Applications
=======================================================================

🔍 > ask What are the types of machine learning?

💭 Question: What are the types of machine learning?
=======================================================================
🤖 Answer: There are three main types of machine learning:

1. Supervised Learning - Learning from labeled training data where the 
   algorithm maps inputs to known outputs. Common for classification and 
   regression tasks.

2. Unsupervised Learning - Learning from unlabeled data to find patterns 
   and structures. Used for clustering and dimensionality reduction.

3. Reinforcement Learning - Learning through trial and error where an agent 
   receives rewards or penalties. Used in game playing and robotics.
=======================================================================

🔍 > list

📚 Loaded Documents:
=======================================================================
   1. python_basics.txt
      📊 3,542 characters, ~542 words
   2. machine_learning.txt
      📊 5,241 characters, ~782 words
   3. web_development.txt
      📊 8,934 characters, ~1,324 words
=======================================================================

🔍 > exit

👋 Goodbye!
```

## Supported Document Formats

- **PDF**: `.pdf`
- **Microsoft Word**: `.docx`, `.doc`
- **Plain Text**: `.txt`
- **Markdown**: `.md`
- **HTML**: `.html`
- **PowerPoint**: `.pptx`

## How It Works

### Architecture

```
┌─────────────────┐
│  User Question  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  Get Relevant Context   │
│  (from loaded docs)     │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Build Prompt with      │
│  Context + Question     │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  LLM Inference          │
│  (llama.cpp)            │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Stream Answer to User  │
└─────────────────────────┘
```

### Document Processing Flow

1. **Load**: User specifies a directory
2. **Scan**: Find all supported document files
3. **Parse**: Docling converts each document to text/markdown
4. **Store**: Documents are kept in memory for quick access
5. **Query**: User asks a question
6. **Retrieve**: Relevant context is extracted from documents
7. **Generate**: LLM generates an answer based on context
8. **Stream**: Answer is streamed back to the user

## Tips for Best Results

### 1. Document Organization

- Keep related documents in the same directory
- Use descriptive filenames
- Organize by topic or category

### 2. Question Formulation

**Good Questions:**
- "What are the main features of Python?"
- "Explain the types of machine learning"
- "What frameworks are mentioned for web development?"
- "Compare supervised and unsupervised learning"

**Less Effective:**
- "Tell me everything" (too broad)
- "What does the first document say?" (vague reference)
- Questions about information not in the documents

### 3. Document Size

- The system uses a 4096 token context window
- For very large documents, only a portion will be included in the context
- Consider splitting very large documents into smaller, topic-focused files

### 4. Multiple Documents

- Load multiple related documents for comprehensive answers
- The system will pull context from all loaded documents
- Works best with 5-10 documents at a time

## Customization

### Adjusting Context Size

In `08_hackathon.py`, modify the `n_ctx` parameter:

```python
self.llm = Llama(
    model_path=str(model_path),
    n_ctx=4096,  # Increase for larger context
    verbose=False
)
```

### Changing Response Length

Modify `max_tokens` in the `answer_question` method:

```python
response = self.llm(
    prompt,
    max_tokens=500,  # Increase for longer answers
    temperature=0.7,
    stream=True
)
```

### Temperature Settings

- **Lower (0.1-0.3)**: More deterministic, factual answers
- **Medium (0.5-0.7)**: Balanced creativity and accuracy
- **Higher (0.8-1.0)**: More creative, varied responses

## Advanced Features to Add

Here are some ideas for extending the hackathon project:

### 1. Vector-Based Retrieval

Replace simple text chunking with semantic search using embeddings:
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(chunks)
```

### 2. Document Summarization

Add a command to summarize loaded documents:
```python
def summarize_document(self, doc_path: str) -> str:
    # Implementation
```

### 3. Citation/Source Tracking

Include which document(s) the answer came from:
```python
print("📚 Source: python_basics.txt")
```

### 4. Multi-turn Conversations

Add conversation history to maintain context across questions:
```python
conversation_history = []
```

### 5. Export Functionality

Save Q&A sessions to a file:
```python
def export_session(self, filename: str):
    # Save questions and answers
```

### 6. Web Interface

Build a simple web UI using Flask or Streamlit:
```python
import streamlit as st

st.title("Document Q&A System")
```

### 7. Batch Question Processing

Process multiple questions at once from a file:
```python
def batch_qa(self, questions_file: str):
    # Process all questions
```

## Troubleshooting

### Documents Not Loading

**Issue**: Documents fail to load or show as empty

**Solutions**:
- Ensure docling is installed: `pip install docling`
- Check file permissions
- Verify document format is supported
- Try with sample documents first

### Out of Memory

**Issue**: System runs out of memory with many documents

**Solutions**:
- Reduce `n_ctx` in the Llama initialization
- Load fewer documents at once
- Process documents in batches

### Poor Answer Quality

**Issue**: Answers are not relevant or accurate

**Solutions**:
- Ensure questions are related to document content
- Adjust temperature parameter (try 0.3-0.5 for factual answers)
- Use more specific questions
- Check that documents were loaded correctly with `list`

### Slow Performance

**Issue**: Responses take a long time

**Solutions**:
- Enable GPU acceleration (see main README)
- Use a smaller quantized model (Q2_K or Q4_K_M)
- Reduce `max_tokens` for shorter responses
- Reduce `n_ctx` if you don't need large context

## Performance Benchmarks

Approximate performance on different hardware:

| Hardware | Model | Speed (tokens/sec) |
|----------|-------|--------------------|
| CPU (Intel i7) | Q2_K 3B | ~8-12 tokens/sec |
| CPU (M1 Mac) | Q2_K 3B | ~15-20 tokens/sec |
| GPU (RTX 3060) | Q4_K_M 7B | ~40-60 tokens/sec |
| GPU (RTX 4090) | Q4_K_M 7B | ~100-150 tokens/sec |

## Contributing

Want to improve this hackathon project? Consider:

1. Adding new document format support
2. Implementing better retrieval algorithms
3. Creating a web interface
4. Adding multi-language support
5. Improving error handling
6. Writing unit tests
7. Adding configuration file support

## Resources

- [Docling Documentation](https://github.com/docling-lib/docling)
- [llama.cpp](https://github.com/ggerganov/llama.cpp)
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [RAG (Retrieval-Augmented Generation)](https://arxiv.org/abs/2005.11401)

## License

This hackathon project is provided for educational purposes.

---

**Happy Hacking! 🚀**

Built for the llama.cpp workshop hackathon
