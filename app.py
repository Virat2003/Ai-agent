from weather_agent import agent
import streamlit as st

# Page Config
st.set_page_config(
    page_title="AI Weather & News Assistant",
    page_icon="🌤️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}

.stChatMessage {
    border-radius: 15px;
    padding: 10px;
}

.user-box {
    background: #1f2937;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
}

.bot-box {
    background: #111827;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
}

.title {
    text-align:center;
    font-size:40px;
    font-weight:bold;
    color:#4CAF50;
}

.subtitle {
    text-align:center;
    color:gray;
    margin-bottom:20px;
}

.footer {
    text-align:center;
    color:gray;
    margin-top:30px;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="title">🌤 AI Weather & News Assistant</p>',
            unsafe_allow_html=True)

st.markdown(
    '<p class="subtitle">Get weather updates and latest news using AI Agents</p>',
    unsafe_allow_html=True
)

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")
    st.info(
        """
        Available Tools:
        
        🌦 Weather Tool
        
        📰 News Tool
        
        🤖 Mistral Agent
        """
    )

    st.divider()

    st.success("Agent Ready")

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User Input
prompt = st.chat_input("Ask about weather or news...")

if prompt:

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            result = agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                }
            )

            response = result["messages"][-1].content

            st.markdown(response)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

# Footer
st.markdown(
    """
    <div class="footer">
        Built with LangChain • Mistral AI • Tavily • OpenWeather
    </div>
    """,
    unsafe_allow_html=True
)