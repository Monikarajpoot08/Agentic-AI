from agents import build_reader_agent, build_search_agent, writer_chain,critic_chain

#creating base function
def run_research_pipeline(topic: str) -> dict:
    state= {}

    # 1.search agent working
    print("\n"+" = " *50) 

    print("step 1 - search agent is working... ")
    print("="*50)
    #object is made from build_search_agent
    search_agent = build_search_agent()
    search_result=search_agent.invoke(
        {
            "messages": [("user", f"Find recent , reliable and detailed information about: {topic}")]
        }
    )
    state["search_results"] = search_result['messages'][-1].content
    #print("\n search result  ", state['search_results'])

    # 2. reader agent
    print("\n"+" = " *50)
    print("step 2 - reader agent is scarping top resources... ")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
    "messages": [{
        "role": "user",
        "content":
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
          }]
       })
    state["scraped_content"] = reader_result["messages"][-1].content
    #print("\n scraped content\n", state["scraped_content"])

    # Writer chain
    print("\n"+" = " *50)
    print("step 3- writer is drafting the report ... ")
    print("="*50)

    # Both research's output would be send as an input in this writer chain
    # inputs here: {topic},{research} 
    research_combined={
        f"SEARCH RESULTS: \n { state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT: \n {state['scraped_content']}"
    }
    
    state["report"]= writer_chain.invoke(
        {
            "topic" : topic,
            "research": research_combined
        }
    ) #now the overall report of the tpoic would be created

    print("\n Final Report\n", state['report'])

    # Critic chain

    print("\n"+" = " *50)
    print("step 4- critic is reviewing the report... ")
    print("="*50)
    #input : report
    state["feedback"]= critic_chain.invoke(
        {
           "report": state['report']
        }
    )

    print("\n critic report \n", state['feedback'])

    return state

#calling pipeline file
if __name__ == "__main__":
    topic= input("\n Enter a research topic:  ")
    run_research_pipeline(topic)




