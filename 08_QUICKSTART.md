# Quick Start: Module 8 - Document Q&A

## 🚀 Installation

```bash
# Install dependencies
pip install -r requirements.txt

# This installs:
# - llama-cpp-python (for LLM inference)
# - docling (for document parsing)
```

## ▶️ Run the Application

```bash
python 08_hackathon.py
```

## 📖 Basic Usage

### 1. Load Documents

```
🔍 > load sample_documents
```

This will load all documents (PDF, DOCX, TXT, MD, HTML, PPTX) from the specified directory.

### 2. Ask Questions

```
🔍 > ask What is Python used for?
```

Or simply type your question:

```
🔍 > What are the types of machine learning?
```

### 3. List Loaded Documents

```
🔍 > list
```

### 4. Exit

```
🔍 > exit
```

## 💡 Example Session

```bash
$ python 08_hackathon.py

# Load sample documents
🔍 > load sample_documents
✅ Successfully loaded 3 document(s)

# Ask a question
🔍 > What is Python used for?
🤖 Answer: Python is used for web development, data science, 
machine learning, automation, AI, scientific computing, game 
development, and desktop applications...

# Ask another question
🔍 > What are machine learning types?
🤖 Answer: There are three main types of machine learning:
1. Supervised Learning - learning from labeled data
2. Unsupervised Learning - finding patterns in unlabeled data
3. Reinforcement Learning - learning through trial and error...

# Exit
🔍 > exit
👋 Goodbye!
```

## 📁 Using Your Own Documents

```bash
# Load documents from any directory
🔍 > load /path/to/your/documents

# Or use relative paths
🔍 > load ./my_research_papers
```

## 🎯 Tips

1. **Specific Questions**: Ask clear, specific questions for best results
2. **Multiple Documents**: Load 5-10 related documents for comprehensive answers
3. **Document Formats**: Supports PDF, DOCX, TXT, MD, HTML, PPTX
4. **Check Context**: Use `list` to verify which documents are loaded

## 📚 More Information

- Full guide: [HACKATHON_GUIDE.md](HACKATHON_GUIDE.md)
- Main workshop: [README.md](README.md)

## 🎓 What This Does

This application:
1. ✅ Parses documents using **docling** (handles multiple formats)
2. ✅ Extracts text content from your documents
3. ✅ Uses **llama.cpp** for AI inference (runs locally!)
4. ✅ Provides context-aware answers using RAG-like approach
5. ✅ Streams responses in real-time

## ⚡ Key Features

- **Multi-format support**: PDF, Word, Text, Markdown, HTML, PowerPoint
- **Local inference**: No API keys, runs completely offline
- **Interactive CLI**: Easy-to-use command interface
- **Streaming responses**: See answers as they're generated
- **Context-aware**: Pulls relevant information from multiple documents

---

**Ready to start? Run `python 08_hackathon.py` now!** 🚀
