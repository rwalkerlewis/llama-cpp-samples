"""
Module 8: Document Q&A with Docling
Learn: Document parsing, RAG-like Q&A, multi-document inference
"""

import os
from pathlib import Path
from typing import List, Dict
from llama_cpp import Llama
from config import MODEL_PATH, check_model_exists
from docling.document_converter import DocumentConverter


class DocumentQA:
    """Document Q&A system using docling and llama.cpp"""
    
    def __init__(self, model_path: Path):
        """Initialize the Q&A system with a model"""
        print("🔧 Initializing Document Q&A System...")
        self.llm = Llama(
            model_path=str(model_path),
            n_ctx=4096,  # Larger context for document chunks
            verbose=False
        )
        self.converter = DocumentConverter()
        self.documents: Dict[str, str] = {}
        print("✅ System initialized!")
    
    def load_documents_from_directory(self, directory: str) -> int:
        """
        Load all supported documents from a directory using docling
        
        Args:
            directory: Path to the directory containing documents
            
        Returns:
            Number of documents loaded
        """
        print(f"\n📂 Loading documents from: {directory}")
        
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"❌ Directory not found: {directory}")
            return 0
        
        # Supported document formats
        supported_extensions = ['.pdf', '.docx', '.doc', '.txt', '.md', '.html', '.pptx']
        
        doc_files = []
        for ext in supported_extensions:
            doc_files.extend(dir_path.glob(f"*{ext}"))
            doc_files.extend(dir_path.glob(f"**/*{ext}"))  # Recursive search
        
        if not doc_files:
            print(f"⚠️  No supported documents found in {directory}")
            print(f"   Supported formats: {', '.join(supported_extensions)}")
            return 0
        
        loaded_count = 0
        for doc_file in doc_files:
            try:
                print(f"   📄 Processing: {doc_file.name}...")
                
                # Convert document using docling
                result = self.converter.convert(str(doc_file))
                
                # Extract text content
                text_content = result.document.export_to_markdown()
                
                if text_content.strip():
                    self.documents[str(doc_file)] = text_content
                    loaded_count += 1
                    print(f"      ✅ Loaded ({len(text_content)} chars)")
                else:
                    print(f"      ⚠️  Empty document, skipping")
                    
            except Exception as e:
                print(f"      ❌ Error processing {doc_file.name}: {str(e)}")
        
        print(f"\n✅ Successfully loaded {loaded_count} document(s)")
        return loaded_count
    
    def get_relevant_context(self, query: str, max_chars: int = 6000) -> str:
        """
        Get relevant document context for a query
        
        This is a simple implementation that returns chunks from all documents.
        In a production system, you'd use embeddings and vector search.
        
        Args:
            query: User's question
            max_chars: Maximum characters to include in context
            
        Returns:
            Relevant document context
        """
        if not self.documents:
            return "No documents loaded."
        
        # For this hackathon version, we'll include snippets from all documents
        # In production, you'd use semantic search/embeddings
        context_parts = []
        total_chars = 0
        
        for doc_path, content in self.documents.items():
            doc_name = Path(doc_path).name
            
            # Take a chunk from each document
            chunk_size = min(len(content), max_chars // len(self.documents))
            chunk = content[:chunk_size]
            
            context_parts.append(f"=== Document: {doc_name} ===\n{chunk}\n")
            total_chars += len(chunk)
            
            if total_chars >= max_chars:
                break
        
        return "\n".join(context_parts)
    
    def answer_question(self, question: str, stream: bool = True) -> str:
        """
        Answer a question based on loaded documents
        
        Args:
            question: User's question
            stream: Whether to stream the response
            
        Returns:
            Answer to the question
        """
        if not self.documents:
            return "⚠️  No documents loaded. Please load documents first."
        
        # Get relevant context from documents
        context = self.get_relevant_context(question)
        
        # Create a prompt with context and question
        prompt = f"""Based on the following documents, please answer the question.

Documents:
{context}

Question: {question}

Answer: """
        
        if stream:
            # Stream the response
            response = self.llm(
                prompt,
                max_tokens=500,
                temperature=0.7,
                stream=True,
                stop=["Question:", "\n\n\n"]
            )
            
            answer = ""
            for chunk in response:
                if 'choices' in chunk and len(chunk['choices']) > 0:
                    text = chunk['choices'][0].get('text', '')
                    if text:
                        print(text, end="", flush=True)
                        answer += text
            print()  # New line after streaming
            return answer
        else:
            # Non-streaming response
            response = self.llm(
                prompt,
                max_tokens=500,
                temperature=0.7,
                stop=["Question:", "\n\n\n"]
            )
            return response['choices'][0]['text']
    
    def list_loaded_documents(self):
        """Display all loaded documents"""
        if not self.documents:
            print("📚 No documents loaded")
            return
        
        print("\n📚 Loaded Documents:")
        print("=" * 70)
        for i, (doc_path, content) in enumerate(self.documents.items(), 1):
            doc_name = Path(doc_path).name
            char_count = len(content)
            word_count = len(content.split())
            print(f"   {i}. {doc_name}")
            print(f"      📊 {char_count:,} characters, ~{word_count:,} words")
        print("=" * 70)


def main():
    print("=" * 70)
    print("  Module 8: Document Q&A with Docling")
    print("=" * 70)
    
    # Check if model exists
    check_model_exists()
    
    # Initialize Q&A system
    qa_system = DocumentQA(MODEL_PATH)
    
    # Main interaction loop
    print("\n" + "=" * 70)
    print("  Document Q&A Interface")
    print("=" * 70)
    print("\nCommands:")
    print("  load <directory>  - Load documents from a directory")
    print("  list              - List loaded documents")
    print("  ask <question>    - Ask a question about the documents")
    print("  exit              - Exit the program")
    print("=" * 70)
    
    while True:
        try:
            user_input = input("\n🔍 > ").strip()
            
            if not user_input:
                continue
            
            # Parse command
            parts = user_input.split(maxsplit=1)
            command = parts[0].lower()
            
            if command == "exit":
                print("\n👋 Goodbye!")
                break
            
            elif command == "load":
                if len(parts) < 2:
                    print("❌ Please specify a directory: load <directory>")
                    continue
                
                directory = parts[1]
                count = qa_system.load_documents_from_directory(directory)
                
                if count > 0:
                    qa_system.list_loaded_documents()
            
            elif command == "list":
                qa_system.list_loaded_documents()
            
            elif command == "ask":
                if len(parts) < 2:
                    print("❌ Please provide a question: ask <question>")
                    continue
                
                question = parts[1]
                print(f"\n💭 Question: {question}")
                print("=" * 70)
                print("🤖 Answer: ", end="", flush=True)
                
                answer = qa_system.answer_question(question, stream=True)
                print("=" * 70)
            
            elif command == "help":
                print("\nCommands:")
                print("  load <directory>  - Load documents from a directory")
                print("  list              - List loaded documents")
                print("  ask <question>    - Ask a question about the documents")
                print("  exit              - Exit the program")
            
            else:
                # If not a command, treat as a question
                if qa_system.documents:
                    print(f"\n💭 Question: {user_input}")
                    print("=" * 70)
                    print("🤖 Answer: ", end="", flush=True)
                    answer = qa_system.answer_question(user_input, stream=True)
                    print("=" * 70)
                else:
                    print("❌ Unknown command. Type 'help' for available commands.")
                    print("   Or load documents first with: load <directory>")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print("\n✓ Module 8 complete")


if __name__ == "__main__":
    main()
