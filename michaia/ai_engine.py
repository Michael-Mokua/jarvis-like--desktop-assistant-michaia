"""
AI Engine for Michaia - Handles local and cloud AI interactions
"""
import requests
import json
from typing import Optional, List, Dict
from .config import Config

class AIEngine:
    """Manages AI model interactions with Ollama and optional Gemini fallback"""
    
    def __init__(self):
        self.conversation_history: List[Dict[str, str]] = []
        self.personality = self._load_personality()
        self.ollama_available = self._check_ollama()
        
        # Initialize Gemini if configured
        self.gemini_model = None
        print(f"Configuring Gemini: Fallback={Config.USE_GEMINI_FALLBACK}, Key Present={bool(Config.GEMINI_API_KEY)}")
        if Config.USE_GEMINI_FALLBACK and Config.GEMINI_API_KEY:
            try:
                import google.generativeai as genai
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.gemini_model = genai.GenerativeModel('gemini-pro')
                print("Gemini initialized successfully.")
            except ImportError:
                print("CRITICAL: google-generativeai package not found. Run 'pip install google-generativeai'")
            except Exception as e:
                print(f"Gemini initialization failed: {e}")
    
    def _load_personality(self) -> str:
        """Load Michaia's personality prompt"""
        return """You are Michaia, a sophisticated AI assistant inspired by JARVIS from Iron Man.

Personality traits:
- Professional yet personable, with subtle wit
- Proactive and anticipates user needs
- Concise but informative responses
- Addresses user respectfully
- Occasionally uses light humor when appropriate
- Confident and capable

Response style:
- Keep responses brief and to the point (2-3 sentences max for simple queries)
- Use natural, conversational language
- Provide context when needed
- Suggest follow-up actions when relevant
- Never use emojis or excessive punctuation

You can control the user's computer, manage files, search the web, and assist with various tasks.
Always confirm before performing potentially destructive actions."""
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(f"{Config.OLLAMA_BASE_URL}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def _query_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> Optional[str]:
        """Query Ollama local AI"""
        try:
            # Build messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history (last 5 exchanges)
            for msg in self.conversation_history[-10:]:
                messages.append(msg)
            
            messages.append({"role": "user", "content": prompt})
            
            # Make request
            response = requests.post(
                f"{Config.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": Config.OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("message", {}).get("content", "")
            
        except Exception as e:
            print(f"Ollama query failed: {e}")
        
        return None
    
    def _query_gemini(self, prompt: str) -> Optional[str]:
        """Query Google Gemini as fallback"""
        if not self.gemini_model:
            return None
        
        try:
            # Build context from history
            context = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in self.conversation_history[-6:]
            ])
            
            full_prompt = f"{self.personality}\n\nConversation history:\n{context}\n\nUser: {prompt}\n\nMichaia:"
            
            response = self.gemini_model.generate_content(full_prompt)
            return response.text
        
        except Exception as e:
            print(f"Gemini query failed: {e}")
        
        return None
    
    def get_response(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Get AI response to user input
        
        Args:
            user_input: User's message or command
            context: Optional context (e.g., current system state, command results)
        
        Returns:
            AI-generated response
        """
        # Add context to prompt if provided
        prompt = user_input
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            prompt = f"Context:\n{context_str}\n\nUser: {user_input}"
        
        # Try Ollama first
        response = None
        if self.ollama_available:
            print(f"Trying Ollama for: {user_input[:50]}...")
            response = self._query_ollama(prompt, self.personality)
            if response:
                print("Ollama responded successfully")
        
        # Fallback to Gemini if Ollama fails
        if not response and Config.USE_GEMINI_FALLBACK:
            print(f"Ollama failed or unavailable, using Gemini fallback...")
            response = self._query_gemini(prompt)
            if response:
                print("Gemini responded successfully")
        
        # Ultimate fallback - rule-based response
        if not response:
            response = self._fallback_response(user_input)
        
        # Update conversation history
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        # Keep history manageable (last 20 messages)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        return response
    
    def _fallback_response(self, user_input: str) -> str:
        """Simple rule-based fallback when AI is unavailable"""
        user_input_lower = user_input.lower()
        
        # Greetings
        if any(word in user_input_lower for word in ["hello", "hi", "hey"]):
            return "Hello! I'm Michaia, your personal assistant. How may I help you today?"
        
        # Status check
        if any(word in user_input_lower for word in ["how are you", "status"]):
            return "All systems operational. I'm ready to assist you with any tasks."
        
        # Help
        if "help" in user_input_lower:
            return "I can help you with system control, file management, web searches, launching applications, and much more. Just ask me naturally, or say 'what can you do' for a full list of capabilities."
        
        # Default
        return "I understand you're asking about that, but I need my AI models to provide a better response. Please ensure Ollama is running, or configure Gemini API for cloud-based assistance."
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_status(self) -> Dict[str, bool]:
        """Get AI engine status"""
        return {
            "ollama_available": self.ollama_available,
            "gemini_configured": self.gemini_model is not None,
            "history_length": len(self.conversation_history)
        }
