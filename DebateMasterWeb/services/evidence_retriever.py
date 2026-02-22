from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup
import re
import os
import json
from google import genai
from google.genai import types
import pydantic

def scrape_page_text(url, max_words=500):
    """Scrapes the readable text from a URL, limiting the length to save AI tokens."""
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract text from paragraphs
        paragraphs = soup.find_all('p')
        text = " ".join([p.get_text() for p in paragraphs])
        
        # Clean up whitespace and limit length
        clean_text = re.sub(r'\s+', ' ', text).strip()
        words = clean_text.split()
        return " ".join(words[:max_words])
    except Exception as e:
        print(f"Scrape error for {url}: {e}")
        return ""

def fetch_live_matter_context(search_query):
    """Searches the internet and compiles a fact-sheet for the AI."""
    try:
        with DDGS() as ddgs:
            # Search for the top 3 results
            results = list(ddgs.text(search_query, max_results=3))
            
        compiled_research = []
        for res in results:
            url = res.get('href', '')
            title = res.get('title', '')
            snippet = res.get('body', '')
            
            # Scrape the full page for deeper context, limited to 300 words per page
            page_text = scrape_page_text(url, max_words=300)
            
            context = f"Source ({url}) - {title}:\nSnippet: {snippet}\nPage Excerpt: {page_text}\n"
            compiled_research.append(context)
            
        return "\n---\n".join(compiled_research)
    except Exception as e:
        print(f"Search error: {e}")
        return ""

class EvidenceCard(pydantic.BaseModel):
    claim: str
    warrant: str
    impact: str
    citation: str

class EvidenceArray(pydantic.BaseModel):
    cards: list[EvidenceCard]

def generate_evidence_cards(query):
    """
    Orchestrates the search, scraping, and LLM synthesis.
    Returns a JSON-serializable list of Evidence Cards.
    """
    # 1. Retrieve web context
    web_context = fetch_live_matter_context(query)
    
    if not web_context:
        return {"error": "Failed to retrieve search results."}
        
    # 2. Synthesize using Gemini
    try:
        if not os.environ.get("GEMINI_API_KEY"):
            # Mock return if no API key
            return {"cards": [
                {
                    "claim": f"Mock Claim for '{query}'",
                    "warrant": "Mock Warrant based on imaginary data.",
                    "impact": "Mock Impact statement.",
                    "citation": "simulated_source.com"
                }
            ]}
            
        llm_client = genai.Client()
        
        system_prompt = """
        You are an expert Debate Researcher. You have been provided raw web search results and excerpts.
        Distill the factual information into 2-3 highly rigorous "Evidence Cards".
        Each card must have:
        1. Claim: The core factual assertion.
        2. Warrant: The underlying logic or statistical proof found in the text.
        3. Impact: Why this fact matters in a debate context.
        4. Citation: The URL the data came from.
        """
        
        response = llm_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=system_prompt + f"\n\nSearch Query: {query}\n\nRetrieved Web Context:\n{web_context}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EvidenceArray,
                temperature=0.2
            ),
        )
        
        return json.loads(response.text)
        
    except Exception as e:
        print(f"Evidence LLM Error: {str(e)}")
        return {"error": str(e)}
