"""
RAG Chain Module

This module implements the Retrieval-Augmented Generation (RAG) chain using LangChain.
It combines document retrieval, Groq AI integration, and conversation memory to provide
intelligent tutoring responses.
"""

import os
from typing import List, Dict, Any
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, AIMessage
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from app.vector_store import VectorStore

class RAGChain:
    """
    Implements RAG (Retrieval-Augmented Generation) chain with Groq AI integration.
    
    Combines document retrieval, LLM processing, and conversation memory to provide
    contextual and intelligent responses for tutoring.
    """
    
    def __init__(self, vector_store: VectorStore, model_name: str = "gemma2-9b-it"):
        """
        Initialize the RAG chain.
        
        Args:
            vector_store (VectorStore): Vector store for document retrieval
            model_name (str): Groq model name to use
        """
        self.vector_store = vector_store
        self.model_name = model_name
        
        # Initialize Groq LLM
        self.llm = ChatGroq(
            groq_api_key=os.getenv('GROQ_API_KEY'),
            model_name=model_name,
            temperature=0.4,
            max_tokens=2048
        )
        
        # Initialize conversation memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Define the prompt template
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question", "chat_history"],
            template="""
You are a helpful AI tutor. Use the following context to answer the user's question.
If the context doesn't contain relevant information, use your general knowledge to help.

Context:
{context}

Chat History:
{chat_history}

User Question: {question}

Please provide a clear, educational response that helps the user understand the topic.
If the context is relevant, reference it in your answer. Be conversational and encouraging.
"""
        )
    
    def change_model(self, model_name: str):
        """
        Change the Groq model being used.
        
        Args:
            model_name (str): New model name
        """
        self.model_name = model_name
        self.llm = ChatGroq(
            groq_api_key=os.getenv('GROQ_API_KEY'),
            model_name=model_name,
            temperature=0.7,
            max_tokens=2048
        )
        print(f"Switched to model: {model_name}")
    
    def get_available_models(self) -> List[str]:
        """
        Get list of available Groq models.
        
        Returns:
            List[str]: List of available model names
        """
        return [
            "gemma2-9b-it",
            "meta-llama/llama-4-scout-17b-16e-instruct",
            "moonshotai/kimi-k2-instruct"
        ]
    
    def query(self, question: str, k_docs: int = 5) -> Dict[str, Any]:
        """
        Process a user query using RAG.
        
        Args:
            question (str): User's question
            k_docs (int): Number of documents to retrieve
            
        Returns:
            Dict[str, Any]: Response with answer and metadata
        """
        try:
            # Debug: Check vector store stats
            print(f"Vector store has {self.vector_store.get_document_count()} documents")
            
            # Retrieve relevant documents
            retrieved_docs = self.vector_store.search(question, k=k_docs)
            print(f"Retrieved {len(retrieved_docs)} documents for query: '{question}'")
            
            # Prepare context from retrieved documents
            if retrieved_docs:
                context = "\n\n".join([doc[0] for doc in retrieved_docs])
                sources = [doc[2].get('source', 'Unknown') for doc in retrieved_docs]
                print(f"Context length: {len(context)} characters")
            else:
                context = "No relevant documents found in the knowledge base."
                sources = []
                print("No documents retrieved - using general knowledge only")
            
            # Get chat history
            chat_history = self.memory.chat_memory.messages
            
            # Format chat history for prompt
            formatted_history = ""
            for i in range(0, len(chat_history), 2):
                if i + 1 < len(chat_history):
                    formatted_history += f"User: {chat_history[i].content}\n"
                    formatted_history += f"Assistant: {chat_history[i+1].content}\n\n"
            
            # Create prompt
            prompt = self.prompt_template.format(
                context=context,
                question=question,
                chat_history=formatted_history
            )
            
            # Generate response
            response = self.llm.invoke([HumanMessage(content=prompt)])
            answer = response.content
            
            # Update memory
            self.memory.chat_memory.add_user_message(question)
            self.memory.chat_memory.add_ai_message(answer)
            
            return {
                'answer': answer,
                'sources': sources,
                'context_used': bool(retrieved_docs),
                'model_used': self.model_name,
                'documents_retrieved': len(retrieved_docs)
            }
            
        except Exception as e:
            error_msg = f"Error processing query: {str(e)}"
            print(error_msg)
            return {
                'answer': f"I apologize, but I encountered an error: {str(e)}. Please try again.",
                'sources': [],
                'context_used': False,
                'model_used': self.model_name,
                'documents_retrieved': 0,
                'error': True
            }
    
    def clear_memory(self):
        """Clear the conversation memory."""
        self.memory.clear()
        print("Conversation memory cleared")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about the conversation memory."""
        messages = self.memory.chat_memory.messages
        return {
            'total_messages': len(messages),
            'user_messages': len([m for m in messages if isinstance(m, HumanMessage)]),
            'ai_messages': len([m for m in messages if isinstance(m, AIMessage)])
        }
    
    def get_chain_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the RAG chain."""
        vector_stats = self.vector_store.get_stats()
        memory_stats = self.get_memory_stats()
        
        return {
            'model_name': self.model_name,
            'vector_store': vector_stats,
            'memory': memory_stats,
            'available_models': self.get_available_models()
        } 