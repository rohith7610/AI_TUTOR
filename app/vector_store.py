"""
Vector Store Module

This module manages FAISS-based vector storage for document embeddings.
It uses Sentence-BERT for text embedding and provides efficient similarity search
capabilities for the RAG system.
"""

import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Optional
import json

class VectorStore:
    """
    Manages FAISS vector store for document embeddings and similarity search.
    
    Uses Sentence-BERT for text embedding and FAISS for efficient similarity
    search and retrieval of relevant documents.
    """
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2', index_path: str = 'vector_store'):
        """
        Initialize the vector store.
        
        Args:
            model_name (str): Sentence-BERT model name for embeddings
            index_path (str): Path to store FAISS index and metadata
        """
        self.model_name = model_name
        self.index_path = index_path
        self.metadata_path = f"{index_path}_metadata.json"
        
        # Initialize Sentence-BERT model
        self.embedding_model = SentenceTransformer(model_name)
        
        # Initialize FAISS index
        self.dimension = self.embedding_model.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        
        # Store document metadata
        self.documents = []
        self.document_metadata = []
        
        # Load existing index if available
        self._load_index()
    
    def _load_index(self):
        """Load existing FAISS index and metadata if available."""
        try:
            if os.path.exists(f"{self.index_path}.index"):
                print(f"Loading FAISS index from {self.index_path}.index")
                self.index = faiss.read_index(f"{self.index_path}.index")
                print(f"FAISS index loaded with {self.index.ntotal} vectors")
                
            if os.path.exists(self.metadata_path):
                print(f"Loading metadata from {self.metadata_path}")
                with open(self.metadata_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.documents = data.get('documents', [])
                    self.document_metadata = data.get('metadata', [])
                    
                print(f"Loaded existing vector store with {len(self.documents)} documents")
            else:
                print(f"Metadata file not found at {self.metadata_path}")
        except Exception as e:
            print(f"Could not load existing index: {str(e)}")
            # Reset to empty state
            self.index = faiss.IndexFlatIP(self.dimension)
            self.documents = []
            self.document_metadata = []
    
    def _save_index(self):
        """Save FAISS index and metadata to disk."""
        try:
            # Save FAISS index
            print(f"Saving FAISS index to {self.index_path}.index with {self.index.ntotal} vectors")
            faiss.write_index(self.index, f"{self.index_path}.index")
            
            # Save metadata
            metadata = {
                'documents': self.documents,
                'metadata': self.document_metadata
            }
            print(f"Saving metadata to {self.metadata_path} with {len(self.documents)} documents")
            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
                
            print("Vector store saved successfully")
        except Exception as e:
            print(f"Error saving index: {str(e)}")
    
    def add_documents(self, texts: List[str], metadata: Optional[List[dict]] = None):
        """
        Add documents to the vector store.
        
        Args:
            texts (List[str]): List of text chunks to add
            metadata (Optional[List[dict]]): Metadata for each text chunk
        """
        if not texts:
            return
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(texts, convert_to_tensor=False)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Add to FAISS index
        print(f"Adding {len(embeddings)} embeddings to FAISS index")
        self.index.add(embeddings.astype('float32'))
        print(f"FAISS index now has {self.index.ntotal} vectors")
        
        # Store documents and metadata
        self.documents.extend(texts)
        print(f"Added {len(texts)} documents to memory. Total documents: {len(self.documents)}")
        
        if metadata:
            self.document_metadata.extend(metadata)
            print(f"Added {len(metadata)} metadata entries")
        else:
            # Create default metadata
            default_metadata = [{'source': f'document_{i}', 'chunk_id': i} 
                              for i in range(len(self.documents) - len(texts), len(self.documents))]
            self.document_metadata.extend(default_metadata)
            print(f"Created {len(default_metadata)} default metadata entries")
        
        # Save updated index
        self._save_index()
        
        print(f"Successfully added {len(texts)} documents to vector store. Total: {len(self.documents)}")
    
    def search(self, query: str, k: int = 5) -> List[Tuple[str, float, dict]]:
        """
        Search for similar documents.
        
        Args:
            query (str): Search query
            k (int): Number of results to return
            
        Returns:
            List[Tuple[str, float, dict]]: List of (text, similarity_score, metadata) tuples
        """
        print(f"Searching for query: '{query}' in {len(self.documents)} documents")
        
        if len(self.documents) == 0:
            print("No documents in vector store")
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query], convert_to_tensor=False)
        faiss.normalize_L2(query_embedding)
        
        # Search in FAISS index
        similarities, indices = self.index.search(query_embedding.astype('float32'), k)
        
        # Return results with metadata
        results = []
        for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
            if idx < len(self.documents):
                text = self.documents[idx]
                metadata = self.document_metadata[idx] if idx < len(self.document_metadata) else {}
                results.append((text, float(similarity), metadata))
                print(f"Found document {idx} with similarity {similarity:.3f}")
        
        print(f"Returning {len(results)} results")
        return results
    
    def get_document_count(self) -> int:
        """Get the total number of documents in the store."""
        return len(self.documents)
    
    def clear(self):
        """Clear all documents from the vector store."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.documents = []
        self.document_metadata = []
        self._save_index()
        print("Vector store cleared")
    
    def get_stats(self) -> dict:
        """Get statistics about the vector store."""
        return {
            'total_documents': len(self.documents),
            'embedding_dimension': self.dimension,
            'model_name': self.model_name,
            'index_size': self.index.ntotal if hasattr(self.index, 'ntotal') else 0
        } 