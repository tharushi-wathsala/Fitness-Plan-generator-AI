"""
LLM Client for external language model integrations.
Handles all communication with Groq API and other LLM services.
"""

import os
from groq import Groq
from typing import Optional

class LLMClient:
    """Centralized client for LLM operations."""
    
    def __init__(self):
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        # Prefer env override; otherwise pick a currently supported default
        self.default_model = os.getenv('GROQ_MODEL') or "llama-3.1-8b-instant"
        # Ordered fallback list in case a model is deprecated or unavailable
        self.fallback_models = [
            self.default_model,
            "llama-3.1-8b",
            "llama-3.2-11b-text-preview",
            "llama-guard-3-8b",  # safe but more constrained
        ]
    
    def ask_llama(self, prompt: str, model: Optional[str] = None, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        """
        Send a prompt to the Llama model and return the response.
        
        Args:
            prompt: The input prompt for the model
            model: Model name (defaults to llama3-8b-8192)
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0 to 1.0)
            
        Returns:
            str: The model's response text
            
        Raises:
            Exception: If the API call fails
        """
        # Build a candidate list (requested model first, then fallbacks)
        candidate_models = []
        if model is not None:
            candidate_models.append(model)
        # Ensure uniqueness while preserving order
        for m in self.fallback_models:
            if m not in candidate_models:
                candidate_models.append(m)

        last_error: Optional[Exception] = None
        for candidate in candidate_models:
            try:
                response = self.client.chat.completions.create(
                    model=candidate,
                    messages=[
                        {"role": "system", "content": "You are a helpful AI assistant specialized in fitness and health."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                last_error = e
                # If this looks like a model deprecation or invalid model, try next candidate
                err_text = str(e).lower()
                if "model" in err_text and ("decommissioned" in err_text or "invalid" in err_text or "not found" in err_text):
                    continue
                # For other errors (network, rate limit, etc.), do not iterate blindly
                break

        # If we reach here, all candidates failed
        raise Exception(f"LLM API call failed: {last_error}")

# Global instance for easy access
_llm_client = None

def get_llm_client() -> LLMClient:
    """Get the global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client

def ask_llama(prompt: str, model: Optional[str] = None, max_tokens: int = 1000, temperature: float = 0.7) -> str:
    """
    Convenience function to ask the Llama model.
    
    Args:
        prompt: The input prompt for the model
        model: Model name (defaults to llama3-8b-8192)
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature (0.0 to 1.0)
        
    Returns:
        str: The model's response text
    """
    client = get_llm_client()
    return client.ask_llama(prompt, model, max_tokens, temperature)
