from dotenv import load_dotenv
import os
import requests
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_mistralai import ChatMistralAI
from tavily import TavilyClient
from langchain.tools import tool 
from langchain.agents import create_agent         
from langchain.agents.middleware import wrap_tool_call                  


load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_wether(city:str):

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}"

    response = requests.get(url)
    data = response.json()

    if response.status_code != 200:
        return f"Error:{data.get('message', 'could not fetch weather data')}"
    
    temp = data["main"]["temp"]
    desc = data["weather"][0]["description"]

    weather = {
        "city":city,
        "temperature":temp,
        "description":desc
    }
    # print(temp,desc)
    
    
    # print(data)

    return weather



# get_wether("Mumbai")
@tool
def weather_tool(city:str):
    """"
    Get current weather of a city 
    """
    return get_wether(city)

# result = weather_tool.invoke("Mumbai")
# print(result)



tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def get_news(city:str) -> str :
    """
    get the latest news about the city
    """

    query = f"latest news about the city {city}"
    response = tavily_client.search(
        query=query,
        search_depth="basic",
        max_results=5
    )

    news = []

    for i in response["results"]:
        news.append(f"Title:{i['title']}\n"
                    f"Content:{i['content']}\n"
                    f"URL:{i['url']}\n")
        
    return "\n\n".join(news)



# result2 = get_news.invoke("Mumbai")    
# print(result2)


llm = ChatMistralAI(model="mistral-small-2603")

# tools = {
#     "weather_tool":weather_tool,
#     "get_news":get_news
# }


# llm_with_tools = llm.bind_tools([
#     weather_tool,
#     get_news
# ])

# Agent Loop - Very important
# messages = []

# while True:
#     user_input = input("you: ")
#     if user_input.lower() == "exit":
#         break

#     messages.append(HumanMessage(content=user_input))


    # while True:  # this loop is for tools
    #     result = llm_with_tools.invoke(messages)
    #     messages.append(result) 

    #     if result.tool_calls:
    #         for tool_call in result.tool_calls:
    #             tool_name = tool_call["name"]

    #             # Human in the loop
    #             confirm = input(f"Agents wants to call {tool_name} Approve (yes/no)")
    #             if confirm.lower() == "no":
    #                 print("tool call denied and i cannot get the latest information")
    #                 break

    #             # execute tools
    #             tool_result = tools[tool_name].invoke(tool_call)

    #             messages.append(ToolMessage(
    #                 content=str(tool_result),
    #                 tool_call_id=tool_call["id"]
    #             ))
    #         continue
    #     else:
    #         print(result.content)
    #         break

@wrap_tool_call
def human_approval(request, handler):
    """
    Ask for human approval before every tool call. 
    """
    tool_name = request.tool_call["name"]
    confirm = input(f"agents want to call {tool_name}. Approve ? (yes/no): ")

    if confirm.lower() == "no":
        return ToolMessage(
            content="Tool call denied",
            tool_call_id=request.tool_call["id"]
        )
    result = handler(request)
    return result

agent = create_agent(model="mistral-small-2603", 
                     tools=[weather_tool,get_news],
                     system_prompt="You are a helpful assistant. Be concise and accurate",
                     middleware=[human_approval])

while True:
    user_input = input("user: ")
    if user_input =="exit":
        break
    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_input}]}
    )
    print(result["messages"][-1].content)

            






