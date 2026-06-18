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


llm = ChatMistralAI(model="mistral-small-2603")



# @wrap_tool_call
# def human_approval(request, handler):
#     """
#     Ask for human approval before every tool call. 
#     """
#     tool_name = request.tool_call["name"]
#     confirm = input(f"agents want to call {tool_name}. Approve ? (yes/no): ")

#     if confirm.lower() == "no":
#         return ToolMessage(
#             content="Tool call denied",
#             tool_call_id=request.tool_call["id"]
#         )
#     result = handler(request)
#     return result

agent = create_agent(model="mistral-small-2603", 
                     tools=[weather_tool,get_news],
                     system_prompt="You are a helpful assistant. Be concise and accurate")