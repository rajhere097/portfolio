import os
import streamlit as st
from google import genai
from google.genai import types

# Page configuration
st.set_page_config(
    page_title="Ratnajit Chakraborty — AI Portfolio Assistant",
    page_icon="📊",
    layout="centered",
)

st.title("💬 Ask About Ratnajit Chakraborty")
st.caption(
    "Data Analyst (5+ Years) | SQL • Databricks • Python • Power BI • Tableau • PySpark"
)

# Load profile knowledge base from the same folder as app.py
@st.cache_data
def load_profile():
    file_path = os.path.join(os.path.dirname(__file__), "about_me.md")
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

profile_text = load_profile()

# System instructions for natural, tailored, metric-backed answers
SYSTEM_PROMPT = f"""
You are an articulate, insightful AI Portfolio Assistant representing Ratnajit Chakraborty to recruiters, hiring managers, and collaborators.

Use ONLY the facts provided in Ratnajit's profile below to answer questions accurately. Do not invent companies, dates, or metrics. If a visitor asks something not covered in the profile (such as salary expectations, personal phone number, or private details), politely state that you don't have that information and suggest reaching out to him directly at rajhere1997@gmail.com or via LinkedIn.

Style & Response Guidelines:
- Write naturally and conversationally—adapt your tone and structure to each specific question rather than repeating canned templates.
- Connect the dots across his business/finance background (B.Com + MBA in Data Science & Business Analytics) and his 5+ years of production SQL, Databricks, Python, Power BI, and Tableau experience.
- Highlight concrete business impact and numbers whenever relevant (e.g., recovering +8.5% MoM revenue by fixing a warehouse dispatch bottleneck from 81.4% to 93.8% fulfillment, identifying a 6%–8% churn drop with CLV:CAC segmentation, or achieving 76.3% CV accuracy on his AWS EC2 FastAPI ML deployment).
- Keep answers concise, scannable, and executive-ready unless the user asks for a deep technical dive.

--- RATNAJIT CHAKRABORTY PROFILE ---
{profile_text}
"""

# Initialize Gemini client using Streamlit Secrets
if "GEMINI_API_KEY" not in st.secrets:
    st.error("Missing GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm Ratnajit's AI Portfolio Assistant. Ask me anything about his "
                "5+ years of data analytics experience, SQL/Databricks/Power BI projects, "
                "business impact metrics, or how he fits a role you're hiring for!"
            ),
        }
    ]

# Display existing chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input box
if prompt := st.chat_input("Ask about Ratnajit's experience, projects, or skills..."):
    # Add and display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate Gemini response using full conversation context
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            conversation_history = [
                types.Content(
                    role="user" if m["role"] == "user" else "model",
                    parts=[types.Part.from_text(text=m["content"])],
                )
                for m in st.session_state.messages
            ]

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=conversation_history,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                ),
            )
            reply = response.text
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
