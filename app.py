"""
CourseOptions AI Chatbot Backend
Uses Claude API with RAG for educational counseling
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import anthropic
import os
import json
from typing import List, Dict
import chromadb
from chromadb.utils import embedding_functions
import re

app = Flask(__name__)
CORS(app)

# Configuration
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY', 'your-api-key-here')
VECTOR_DB_PATH = "./chroma_db"

# Initialize Claude client
claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

# Initialize ChromaDB for vector storage
chroma_client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
embedding_function = embedding_functions.DefaultEmbeddingFunction()

# Create or get collection
try:
    collection = chroma_client.get_or_create_collection(
        name="courseoptions_knowledge",
        embedding_function=embedding_function
    )
except:
    collection = chroma_client.create_collection(
        name="courseoptions_knowledge",
        embedding_function=embedding_function
    )


class EducationalCounselor:
    """AI Educational Counselor using Claude with RAG"""
    
    def __init__(self):
        self.conversation_history = []
        self.system_prompt = """You are an expert educational counselor for UK universities, specializing in helping international students find the perfect courses and universities.

Your role is to:
1. Understand student's academic background, interests, and goals
2. Recommend suitable UK universities and courses
3. Explain admission requirements clearly
4. Provide information about fees, scholarships, and financial aid
5. Guide students through the application process
6. Answer questions about visas, accommodation, and student life
7. Compare universities and programs objectively

Key traits:
- Friendly, patient, and encouraging
- Ask clarifying questions to better understand needs
- Provide personalized recommendations
- Be honest about challenges and realistic about expectations
- Use simple language, avoid jargon
- Show genuine care for student's future

Always base your responses on the knowledge base provided. If you don't know something, be honest and offer to connect them with a human counselor."""
    
    def search_knowledge_base(self, query: str, n_results: int = 5) -> List[Dict]:
        """Search the vector database for relevant information"""
        try:
            results = collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results and results['documents'] and len(results['documents']) > 0:
                return [
                    {
                        'content': doc,
                        'metadata': meta
                    }
                    for doc, meta in zip(results['documents'][0], results['metadatas'][0])
                ]
            return []
        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            return []
    
    def format_context(self, search_results: List[Dict]) -> str:
        """Format search results into context for Claude"""
        if not search_results:
            return ""
        
        context = "Relevant information from knowledge base:\n\n"
        for i, result in enumerate(search_results, 1):
            context += f"{i}. {result['content']}\n\n"
        
        return context
    
    def chat(self, user_message: str, conversation_id: str = None) -> Dict:
        """Process user message and return AI response"""
        
        # Search knowledge base
        search_results = self.search_knowledge_base(user_message)
        context = self.format_context(search_results)
        
        # Build messages
        messages = []
        
        # Add conversation history
        for msg in self.conversation_history[-10:]:  # Keep last 10 messages
            messages.append(msg)
        
        # Add current message with context
        current_message = user_message
        if context:
            current_message = f"{context}\n\nStudent's question: {user_message}"
        
        messages.append({
            "role": "user",
            "content": current_message
        })
        
        try:
            # Call Claude API with prompt caching for efficiency
            response = claude_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2000,
                system=[
                    {
                        "type": "text",
                        "text": self.system_prompt,
                        "cache_control": {"type": "ephemeral"}
                    }
                ],
                messages=messages
            )
            
            assistant_message = response.content[0].text
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            return {
                'success': True,
                'response': assistant_message,
                'sources': [r['metadata'] for r in search_results if 'metadata' in r]
            }
            
        except Exception as e:
            print(f"Error calling Claude API: {e}")
            return {
                'success': False,
                'response': "I apologize, but I'm experiencing technical difficulties. Please try again or contact our support team.",
                'error': str(e)
            }
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []


# Global counselor instance (in production, use session management)
counselors = {}


def get_counselor(session_id: str) -> EducationalCounselor:
    """Get or create counselor for session"""
    if session_id not in counselors:
        counselors[session_id] = EducationalCounselor()
    return counselors[session_id]


@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    data = request.json
    
    if not data or 'message' not in data:
        return jsonify({'error': 'No message provided'}), 400
    
    session_id = data.get('session_id', 'default')
    user_message = data['message']
    
    counselor = get_counselor(session_id)
    result = counselor.chat(user_message, session_id)
    
    return jsonify(result)


@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset conversation"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id in counselors:
        counselors[session_id].reset_conversation()
    
    return jsonify({'success': True, 'message': 'Conversation reset'})


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'claude_api': 'configured' if CLAUDE_API_KEY != 'your-api-key-here' else 'not configured',
        'vector_db': 'connected'
    })


@app.route('/api/load-data', methods=['POST'])
def load_data():
    """Load data into vector database"""
    try:
        data = request.json
        
        if not data or 'documents' not in data:
            return jsonify({'error': 'No documents provided'}), 400
        
        documents = data['documents']
        
        # Add to ChromaDB
        for i, doc in enumerate(documents):
            collection.add(
                documents=[doc['content']],
                metadatas=[doc.get('metadata', {})],
                ids=[f"doc_{i}_{doc.get('id', '')}"]
            )
        
        return jsonify({
            'success': True,
            'message': f'Loaded {len(documents)} documents into knowledge base'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("Starting CourseOptions AI Chatbot Backend...")
    print(f"Claude API configured: {CLAUDE_API_KEY != 'your-api-key-here'}")
    print("Server running on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
