import os
import re
import json
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv
from typing import Dict, List, Tuple, Any, Optional
import asyncio
from datetime import datetime

load_dotenv()

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Configure Gemini with new SDK
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY environment variable is not set")

try:
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-pro-latest")
except Exception as e:
    raise RuntimeError(f"Failed to initialize Gemini model: {str(e)}")

# Crustdata API endpoints
CRUSTDATA_ENDPOINTS = {
    "discovery": "https://api.crustdata.com/v1/discovery",
    "enrichment": "https://api.crustdata.com/v1/enrichment",
    "dataset": "https://api.crustdata.com/v1/dataset"
}

# Documentation files
DOC_FILES = [
    "docs/Discovery_And_Enrichment_API.md",
    "docs/examples.md"
]

# Cache configuration
CACHE_EXPIRY = 3600  # 1 hour in seconds
MAX_CACHE_SIZE = 1000  # Maximum number of items in cache

# Rate limiting configuration
MAX_REQUESTS_PER_MINUTE = 60
REQUEST_WINDOW = 60  # seconds

class APIResponse:
    def __init__(self, success: bool, data: Any = None, error: str = None, suggestions: List[str] = None):
        self.success = success
        self.data = data
        self.error = error
        self.suggestions = suggestions or []
        self.timestamp = datetime.now()
    
    def to_dict(self) -> dict:
        """Convert response to dictionary format."""
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "suggestions": self.suggestions,
            "timestamp": self.timestamp.isoformat()
        }

class ResponseCache:
    def __init__(self, expiry: int = CACHE_EXPIRY, max_size: int = MAX_CACHE_SIZE):
        self.cache = {}
        self.expiry = expiry
        self.max_size = max_size
        self.lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[dict]:
        """Get cached response if not expired."""
        async with self.lock:
            if key in self.cache:
                entry = self.cache[key]
                if (datetime.now() - entry["timestamp"]).seconds < self.expiry:
                    return entry["data"]
                del self.cache[key]
            return None
    
    async def set(self, key: str, value: dict):
        """Cache response with timestamp."""
        async with self.lock:
            if len(self.cache) >= self.max_size:
                # Remove oldest entry
                oldest = min(self.cache.items(), key=lambda x: x[1]["timestamp"])
                del self.cache[oldest[0]]
            
            self.cache[key] = {
                "data": value,
                "timestamp": datetime.now()
            }

# Initialize cache
response_cache = ResponseCache()

class RateLimiter:
    def __init__(self, max_requests: int = MAX_REQUESTS_PER_MINUTE, window: int = REQUEST_WINDOW):
        self.max_requests = max_requests
        self.window = window
        self.requests = []
        self.lock = asyncio.Lock()
    
    async def check_limit(self, client_id: str) -> bool:
        """Check if request is within rate limit."""
        async with self.lock:
            now = datetime.now()
            # Remove old requests
            self.requests = [req for req in self.requests 
                           if (now - req["timestamp"]).seconds < self.window 
                           and req["client_id"] == client_id]
            
            if len(self.requests) >= self.max_requests:
                return False
            
            self.requests.append({
                "timestamp": now,
                "client_id": client_id
            })
            return True

# Initialize rate limiter
rate_limiter = RateLimiter()

async def execute_api_request(endpoint: str, params: dict) -> APIResponse:
    """Execute an API request and analyze the response."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(endpoint, json=params, timeout=30.0)
            
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                return APIResponse(False, error="Invalid JSON response", suggestions=[
                    "Check if the API endpoint is correct",
                    "Verify the response format"
                ])

            if response.status_code == 200:
                return APIResponse(True, data=response_data)
            
            # Analyze error response and provide suggestions
            error_msg = response_data.get('error', {}).get('message', str(response.text))
            suggestions = analyze_error_and_suggest_fixes(error_msg, params, endpoint)
            
            return APIResponse(False, error=error_msg, suggestions=suggestions)
            
    except httpx.TimeoutException:
        return APIResponse(False, error="Request timed out", suggestions=[
            "Check your internet connection",
            "The API endpoint might be experiencing high latency",
            "Consider increasing the timeout value"
        ])
    except Exception as e:
        return APIResponse(False, error=str(e), suggestions=[
            "Verify the API endpoint is accessible",
            "Check your network connection",
            "Ensure the request payload is properly formatted"
        ])

def analyze_error_and_suggest_fixes(error_msg: str, params: dict, endpoint: str) -> List[str]:
    """Analyze API errors and suggest fixes."""
    suggestions = []
    
    # Common error patterns and their fixes
    if "authentication" in error_msg.lower() or "unauthorized" in error_msg.lower():
        suggestions.extend([
            "Check if your API key is valid",
            "Ensure the API key has the necessary permissions",
            "Verify the API key is properly formatted"
        ])
    
    if "validation" in error_msg.lower():
        suggestions.extend([
            "Verify all required fields are present in the request",
            "Check the data types of all parameters",
            "Ensure values are within acceptable ranges"
        ])
    
    if "rate limit" in error_msg.lower():
        suggestions.extend([
            "Implement request rate limiting",
            "Consider upgrading your API plan",
            "Add exponential backoff to your requests"
        ])
    
    # Parameter-specific suggestions
    for param, value in params.items():
        if param in error_msg.lower():
            suggestions.append(f"Check the value of '{param}': {value}")
        if value is None or value == "":
            suggestions.append(f"Parameter '{param}' is empty or null")
    
    return suggestions

async def test_and_fix_api_call(call: dict) -> Tuple[bool, dict, List[str], Any]:
    """Test an API call and attempt to fix any issues."""
    endpoint = call["endpoint"]
    original_params = call["params"]
    
    # Try the original request
    response = await execute_api_request(endpoint, original_params)
    if response.success:
        return True, original_params, ["API call successful"], response.data
    
    # If failed, try to fix common issues
    fixed_params = original_params.copy()
    fixes_applied = []
    
    # Remove null or empty values
    for key in list(fixed_params.keys()):
        if fixed_params[key] is None or fixed_params[key] == "":
            del fixed_params[key]
            fixes_applied.append(f"Removed empty parameter: {key}")
    
    # Try with fixed parameters
    if fixes_applied:
        response = await execute_api_request(endpoint, fixed_params)
        if response.success:
            return True, fixed_params, fixes_applied + ["Fixed API call successful"], response.data
    
    return False, original_params, response.suggestions, None

def extract_api_calls(text: str) -> list[dict]:
    """Extract API calls from text using regex and parse them."""
    # Look for curl commands or JSON payloads
    curl_pattern = r"curl -X POST '([^']+)'[^{]*({[^}]+})"
    json_pattern = r"```json\s*({[^}]+})\s*```"
    
    api_calls = []
    
    # Extract from curl commands
    for match in re.finditer(curl_pattern, text):
        endpoint, payload = match.groups()
        try:
            params = json.loads(payload)
            api_calls.append({"endpoint": endpoint, "params": params})
        except json.JSONDecodeError:
            continue
    
    # Extract from JSON blocks
    for match in re.finditer(json_pattern, text):
        try:
            params = json.loads(match.group(1))
            # Try to determine endpoint from context
            for key, endpoint in CRUSTDATA_ENDPOINTS.items():
                if key in text.lower():
                    api_calls.append({"endpoint": endpoint, "params": params})
                    break
        except json.JSONDecodeError:
            continue
    
    return api_calls

def fetch_documentation():
    """Read and combine content from documentation files."""
    content = []
    
    for doc_file in DOC_FILES:
        try:
            print(f"\n=== Reading documentation from: {doc_file} ===")
            with open(doc_file, 'r', encoding='utf-8') as f:
                file_content = f.read()
                content.append(f"\n## {os.path.basename(doc_file)}\n")
                content.append(file_content)
                print(f"Successfully read {doc_file}")
        except Exception as e:
            print(f"Error reading documentation file: {str(e)}")
            print(f"File being accessed: {doc_file}")
    
    if not content:
        print("Warning: No content was read from documentation files")
        return None
    
    final_content = "\n".join(content)
    print("\n=== Documentation loaded successfully ===")
    return final_content

# Cache for API documentation
api_docs_cache = None

class ChatRequest(BaseModel):
    message: str
    api_key: str

@app.on_event("startup")
async def startup_event():
    """Initialize API documentation cache on startup."""
    global api_docs_cache
    api_docs_cache = fetch_documentation()

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Handle chat requests with improved error handling and caching."""
    if not api_docs_cache:
        raise HTTPException(
            status_code=500, 
            detail={
                "message": "API documentation not loaded",
                "suggestion": "Please try again in a few minutes or contact support"
            }
        )
    
    # Check rate limit
    if not await rate_limiter.check_limit(request.api_key):
        raise HTTPException(
            status_code=429,
            detail={
                "message": "Too many requests",
                "suggestion": f"Please wait {REQUEST_WINDOW} seconds before trying again"
            }
        )
    
    # Check cache
    cache_key = f"{request.api_key}:{request.message}"
    cached_response = await response_cache.get(cache_key)
    if cached_response:
        return cached_response
    
    try:
        # Construct the prompt with context and improved formatting
        prompt = f"""You are a helpful customer support agent for Crustdata's APIs. 
        
        Context:
        {api_docs_cache}
        
        User Question: {request.message}
        
        Guidelines for API Examples:
        1. Ensure completeness and correctness
        2. Include full curl commands or JSON payloads
        3. Use proper code block formatting (```json or ```bash)
        4. Test all API calls before providing them
        5. Fix any issues found during testing
        6. Include error handling examples
        7. Provide clear explanations for each API call
        
        Please provide a clear, concise, and well-structured answer based on the documentation."""
        
        # Get initial response with improved error handling
        try:
            response = model.generate_content(prompt)
            if not response or not response.text:
                raise ValueError("Empty response from model")
            response_text = response.text
        except Exception as e:
            print(f"Gemini API Error: {str(e)}")  # Add logging
            raise HTTPException(
                status_code=500,
                detail={
                    "message": f"Failed to generate response: {str(e)}",
                    "suggestion": "Please try again or rephrase your question"
                }
            )
        
        response_data = {
            "response": response_text,
            "timestamp": datetime.now().isoformat()
        }
        
        # Cache the response
        await response_cache.set(cache_key, response_data)
        return response_data
        
    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        print(f"Unexpected error: {str(e)}")  # Add logging
        raise HTTPException(
            status_code=500,
            detail={
                "message": f"Internal server error: {str(e)}",
                "suggestion": "Please try again or contact support if the issue persists"
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 