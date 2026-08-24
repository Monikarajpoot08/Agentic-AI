# importing necessary libraries to create tools
# Build tools using @tool decorator
from langchain.tools import tool
import requests #for scraping or extracting the content from website importing requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os #for file or folder manaagement
from dotenv import load_dotenv
from rich import print 
load_dotenv()


#  Tool 1 : For web search
#tool for tavily api key
# first load tavily client
tavily= TavilyClient(api_key= os.getenv("TAVILY_API_KEY"))

#we have to create function for creating tool
# it is a normal function, to convert this into a tool 
# use @tool
@tool 
def web_search(query: str) -> str: 
    """Search the web for recent and reliable information on a topic . Returns Titles, URLs and snippet. """

    results= tavily.search(query= query,max_results=5)
    out = [] 
  
    for r in results['results']:
        out.append(
           f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n-----\n".join(out)

#print(web_search.invoke("what is the recent news of war?"))  


#  Tool 2 : For web scraping
@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean  text content from a given URL for deeper reading."""
    # Have to extract texts

    try:
        resp = requests.get(url, timeout=8, headers= {"User-Agent": "Mozilla/5.0"})
        # there will be a raw html(scripts, nav, style , div, footer and all) returned in response 
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script","style","nav","footer"]):
            #removed the tags from the html 
            tag.decompose()
        return soup.get_text(separator=" ", strip= True)[:3000] # extracts 3000 words excluding tags
    except Exception as e: 
        return f"Could not scrape URL: {str(e)}"
#print(scrape_url.invoke("https://www.nbcnews.com/world/iran-war"))




