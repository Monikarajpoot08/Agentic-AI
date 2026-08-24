# This file defines the AI agents and what they are supposed to do
# defines the AI agents and their tasks.
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts  import ChatPromptTemplate
from langchain_core.output_parsers import  StrOutputParser
from tools import web_search , scrape_url 
from dotenv import load_dotenv
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7
)


#creating 1st agent 
def build_search_agent():
    return create_agent(
        model= llm,
        tools = [web_search]
    )

# creating 2nd agent
def build_reader_agent():
    return create_agent(
        model= llm,
        tools= [scrape_url]
    )


# Writer chain
# Writer chain
writer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an expert research writer. Your job is to turn the
research gathered by other agents into a clear, accurate, well-structured
and professional research report.

Use only the information provided in the research.
Do not invent facts, statistics, sources, or URLs.
Adapt the depth and structure of the report to the topic.
Avoid unnecessary repetition and overly specific claims.
"""
        ),
        (
            "human",
            """Write a research report on the following topic.

Topic:
{topic}

Research Gathered:
{research}

Structure the report appropriately for the topic. Include:

- Introduction / Overview
- Key Findings or Main Points
- Important facts, evidence, examples, or developments where relevant
- Conclusion
- Sources / URLs used in the research

Make the report:
- Clear and easy to understand
- Detailed but not unnecessarily long
- Factually grounded in the provided research
- Professional and well organized
- Relevant specifically to the user's topic

Do not force sections that are not relevant to the topic.
"""
        ),
    ]
)


writer_chain= writer_prompt | llm  | StrOutputParser()


#Critic chain
critic_prompt= ChatPromptTemplate.from_messages(
    [
        
        ("system", "You are a sharp and constructive research critic. Be honest and specific"),
        ("human", """ Review the research report below and evaluate it strictly.

Report: 
{report}

Respond in the exact format:

Score: X/10

Strengths:
- ...
- ...

One line verdicts:
..."""),
    ]
)

critic_chain= critic_prompt | llm | StrOutputParser()