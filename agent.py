import os
import ssl
import httpx
import certifi

# Patch SSL to accept NetFree certificates (Python 3.13 + NetFree compatibility)
_orig_create_default_context = ssl.create_default_context
def _patched_create_default_context(*args, **kwargs):
    ctx = _orig_create_default_context(*args, **kwargs)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx
ssl.create_default_context = _patched_create_default_context

# Patch httpx to disable SSL verification globally
_orig_httpx_client = httpx.Client
_orig_httpx_async_client = httpx.AsyncClient

class _PatchedClient(_orig_httpx_client):
    def __init__(self, *args, **kwargs):
        kwargs["verify"] = False
        super().__init__(*args, **kwargs)

class _PatchedAsyncClient(_orig_httpx_async_client):
    def __init__(self, *args, **kwargs):
        kwargs["verify"] = False
        super().__init__(*args, **kwargs)

httpx.Client = _PatchedClient
httpx.AsyncClient = _PatchedAsyncClient

# Patch requests to disable SSL verification globally (used by Tavily)
import requests
from requests import adapters
_orig_send = adapters.HTTPAdapter.send
def _patched_send(self, request, **kwargs):
    kwargs["verify"] = False
    return _orig_send(self, request, **kwargs)
adapters.HTTPAdapter.send = _patched_send
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

SYSTEM_PROMPT = """You are a research assistant. Your job is to collect diverse and reliable sources on a given topic.

When given a topic:
1. Run multiple search queries from different angles (definitions, recent news, expert opinions, examples)
2. Collect at least 5-8 distinct sources
3. For each source return: title, URL, and a short summary (2-3 sentences)
4. Present the sources as a numbered list in this exact format:

[1] Title: <title>
    URL: <url>
    Summary: <summary>

Do not summarize the topic yet — only collect and present the sources."""

def create_agent():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    tools = [TavilySearch(max_results=5)]
    checkpointer = MemorySaver()
    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    return agent
