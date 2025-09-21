import os
import json
import requests
import logging
import time
from typing import Dict, List, Any, Optional, Tuple

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY")
PERPLEXITY_API_URL = "https://api.perplexity.ai/chat/completions"

# Log API key availability (not the key itself)
if PERPLEXITY_API_KEY:
    logger.info("Perplexity API key is available")
    
    # Mask the API key for logging (showing only first 4 and last 4 characters)
    if len(PERPLEXITY_API_KEY) > 10:
        masked_key = PERPLEXITY_API_KEY[:4] + "****" + PERPLEXITY_API_KEY[-4:]
        logger.info(f"API key format: {masked_key}")
    else:
        logger.warning("API key seems too short, please verify it's correct")
else:
    logger.error("Perplexity API key is not set in environment variables")


def validate_api_key() -> Tuple[bool, str]:
    """
    Validate the Perplexity API key with a simple request.
    
    Returns:
        A tuple of (is_valid, error_message)
    """
    if not PERPLEXITY_API_KEY:
        return False, "API key is not set"
    
    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Simple validation request
    simple_data = {
        "model": "llama-3.1-sonar-small-128k-online",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello, this is a test request."}
        ],
        "max_tokens": 10,
        "stream": False
    }
    
    try:
        response = requests.post(
            PERPLEXITY_API_URL,
            headers=headers,
            json=simple_data,
            timeout=5  # 5 second timeout
        )
        
        if response.status_code == 200:
            return True, "API key is valid"
        elif response.status_code == 401:
            return False, "API key is invalid (unauthorized)"
        else:
            return False, f"API validation failed with status code: {response.status_code}"
    
    except requests.exceptions.RequestException as e:
        return False, f"API validation request failed: {str(e)}"


class ChatMessage:
    """Represents a message in a chat conversation."""
    
    def __init__(self, role: str, content: str):
        """
        Initialize a chat message.
        
        Args:
            role: The role of the message sender (system, user, or assistant)
            content: The content of the message
        """
        self.role = role
        self.content = content
    
    def to_dict(self) -> Dict[str, str]:
        """Convert the message to a dictionary format for API requests."""
        return {
            "role": self.role,
            "content": self.content
        }


class PerplexityAPI:
    """Client for interacting with the Perplexity API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Perplexity API client.
        
        Args:
            api_key: The API key for authentication (defaults to env variable)
        """
        self.api_key = api_key or PERPLEXITY_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Validate API key on initialization
        self.is_api_key_valid, self.validation_message = validate_api_key()
        if not self.is_api_key_valid:
            logger.error(f"API key validation failed: {self.validation_message}")
        else:
            logger.info("API key validation successful")
    
    def generate_farming_response(self, query: str) -> Dict[str, Any]:
        """
        Generate a response to a farming-related query.
        
        Args:
            query: The user's farming-related question
            
        Returns:
            The API response containing the generated text
        """
        # First check if API key is valid
        if not self.api_key:
            logger.error("API key is not available")
            return {
                "error": "API key is missing. Please ensure the PERPLEXITY_API_KEY environment variable is set."
            }
        
        if not self.is_api_key_valid:
            logger.error(f"Cannot make API request with invalid API key: {self.validation_message}")
            return {
                "error": f"API key validation failed: {self.validation_message}. Please check your PERPLEXITY_API_KEY."
            }
        
        system_message = ChatMessage(
            "system", 
            "You are a helpful Smart Farming Assistant specialized in farming, crops, plant diseases, "
            "soil management, weather impacts on agriculture, and sustainable farming practices. "
            "Provide accurate, practical advice for farmers. When discussing farming practices, "
            "prioritize sustainable and environmentally friendly approaches. "
            "If asked about plant diseases, provide identification clues and organic treatment options when possible. "
            "If you don't know something, clearly state that rather than providing incorrect information."
        )
        
        user_message = ChatMessage("user", query)
        
        messages = [system_message.to_dict(), user_message.to_dict()]
        
        data = {
            "model": "llama-3.1-sonar-small-128k-online",
            "messages": messages,
            "temperature": 0.2,
            "top_p": 0.9,
            "max_tokens": 500,
            "search_domain_filter": ["perplexity.ai"],
            "return_images": False,
            "return_related_questions": False,
            "search_recency_filter": "month",
            "frequency_penalty": 1,
            "presence_penalty": 0
        }
        
        # Maximum number of retries
        max_retries = 2
        retry_count = 0
        retry_delay = 1  # seconds
        
        while retry_count <= max_retries:
            try:
                logger.debug(f"Sending request to Perplexity API with query: {query}")
                response = requests.post(
                    PERPLEXITY_API_URL,
                    headers=self.headers,
                    json=data,
                    timeout=10  # 10 second timeout
                )
                
                # Log response status
                logger.debug(f"Perplexity API response status code: {response.status_code}")
                
                # Handle different status codes
                if response.status_code == 200:
                    # Success
                    response_data = response.json()
                    logger.debug("Successfully received Perplexity API response")
                    return response_data
                elif response.status_code == 401:
                    # Unauthorized - invalid API key
                    error_msg = "Unauthorized: Invalid API key. Please check your PERPLEXITY_API_KEY."
                    logger.error(error_msg)
                    return {"error": error_msg}
                elif response.status_code in [429, 500, 502, 503, 504]:
                    # Rate limit or server error - eligible for retry
                    if retry_count < max_retries:
                        retry_count += 1
                        wait_time = retry_delay * (2 ** retry_count)  # Exponential backoff
                        logger.warning(f"API request failed with status {response.status_code}. "
                                      f"Retrying in {wait_time} seconds (attempt {retry_count}/{max_retries})")
                        time.sleep(wait_time)
                        continue
                    else:
                        error_msg = f"API request failed with status {response.status_code} after {max_retries} retries"
                        logger.error(error_msg)
                        return {"error": error_msg}
                else:
                    # Other error
                    error_msg = f"API request failed with status code: {response.status_code}"
                    logger.error(error_msg)
                    logger.error(f"Response content: {response.text}")
                    return {"error": error_msg}
                    
            except requests.exceptions.RequestException as e:
                # Handle connection errors
                logger.error(f"Perplexity API error: {e}")
                
                # Check if we should retry
                if retry_count < max_retries:
                    retry_count += 1
                    wait_time = retry_delay * (2 ** retry_count)
                    logger.warning(f"API connection error. Retrying in {wait_time} seconds "
                                 f"(attempt {retry_count}/{max_retries})")
                    time.sleep(wait_time)
                else:
                    error_msg = f"API connection failed after {max_retries} retries: {str(e)}"
                    logger.error(error_msg)
                    return {"error": error_msg}
            
        # This should not be reached, but just in case
        return {"error": "An unexpected error occurred while processing your request"}
    
    def extract_response_content(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract the relevant content from the API response.
        
        Args:
            response: The full API response
            
        Returns:
            Dictionary containing the assistant's response text and any citations
        """
        if "error" in response:
            error_message = response["error"]
            logger.error(f"Received error from API request: {error_message}")
            
            # Customize message based on error type
            if "Unauthorized" in error_message or "Invalid API key" in error_message:
                content = ("Sorry, I can't answer your question at the moment. There's an issue with the API key. "
                          "Please contact the administrator to update the Perplexity API key.")
            elif "timeout" in error_message.lower():
                content = ("Sorry, the request timed out. The service might be experiencing high traffic. "
                          "Please try again in a few moments.")
            elif "rate limit" in error_message.lower() or "429" in error_message:
                content = ("Sorry, we've reached the rate limit for the AI service. "
                          "Please try again in a few minutes.")
            else:
                content = ("Sorry, I encountered an error while trying to answer your question. "
                          "Please try again later.")
            
            return {
                "content": content,
                "citations": [],
                "original_error": error_message
            }
        
        try:
            content = response["choices"][0]["message"]["content"]
            citations = response.get("citations", [])
            
            logger.debug(f"Successfully extracted response content: {content[:50]}...")
            return {
                "content": content,
                "citations": citations
            }
        except (KeyError, IndexError) as e:
            # Handle unexpected response format
            logger.error(f"Error parsing Perplexity API response: {e}")
            logger.error(f"Response structure: {json.dumps(response, indent=2)}")
            
            # Try to extract more detailed error information
            error_detail = "Unknown error format"
            if isinstance(response, dict):
                if "error" in response:
                    error_detail = response["error"]
                elif "message" in response:
                    error_detail = response["message"]
            
            logger.error(f"Detailed error information: {error_detail}")
            
            return {
                "content": "Sorry, I'm having trouble processing your request. Please try again later.",
                "citations": [],
                "original_error": str(e)
            }


# Create a singleton instance for use throughout the application
perplexity_client = PerplexityAPI()