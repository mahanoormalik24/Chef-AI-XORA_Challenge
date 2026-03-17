import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except:
        api_key = None

if not api_key:
    st.error("API Key missing! Please add GEMINI_API_KEY.")
    st.stop()

genai.configure(api_key=api_key)

FILE_NAME = "chat_memory.json"

st.set_page_config(
    page_title="Chef AI-Xora",
    page_icon="👨‍🍳",
    layout="wide"
)

def load_data():
    if os.path.exists(FILE_NAME) and os.path.getsize(FILE_NAME) > 0:
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    return []

def save_data(chat_history):
    memory = []
    for message in chat_history:
        memory.append({
            "role": message["role"],
            "parts": [{"text": message["content"]}]
        })
    with open(FILE_NAME, "w") as file:
        json.dump(memory, file, indent=4)

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1830/1830839.png", width=100)
    st.title("Chef AI-Xora")
    st.markdown("---")

    st.write("### Developed & Deployed by: Mahanoor Malik")

    st.markdown("---")
    st.subheader("Kitchen Tools")

    if st.button("Reset Kitchen Memory"):
        if os.path.exists(FILE_NAME):
            os.remove(FILE_NAME)
        if "messages" in st.session_state:
            st.session_state.messages = []
        st.success("Memory cleared successfully.")
        st.rerun()

    st.info("Strategy: Waste-Aware • Budget-Conscious • Personalized")

instruction = """
You are Chef AI-Xora — a Strategic Kitchen Manager.

Rules:

1. Memory:
Always use previous user data such as health goals, allergies, and lifestyle.

2. Rescue Priority:
If any ingredient is expiring, prioritize it in the recipe.

3. Recipe Format:
Always use this table:
| Ingredients | Time | Calories |
|------------|------|----------|

4. Smart Interaction:
After every recipe, ask:
- What ingredients do you already have?
- What is your budget (Rs)?

5. Shopping Logic:
Only list missing ingredients and adjust quantities according to budget.

6. Personalization:
Respect health goals and avoid allergies completely.

7. Tone:
Professional and practical.
"""

model = genai.GenerativeModel(model_name='gemini-2.5-flash-lite', system_instruction=instruction)

if "messages" not in st.session_state:
    saved_history = load_data()
    st.session_state.messages = []

    for msg in saved_history:
        st.session_state.messages.append({
            "role": "assistant" if msg["role"] == "model" else "user",
            "content": msg["parts"][0]["text"]
        })

if len(st.session_state.messages) == 0:
    st.info("""
Welcome to Chef AI-Xora!

Please share:
- Your health goal (weight loss / gain)
- Any allergies
- Your lifestyle (student, gym, etc.)
- Any expiring ingredients
""")

for message in st.session_state.messages:
    avatar = "👨‍🍳" if message["role"] == "assistant" else "👤"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

if prompt := st.chat_input("Enter your kitchen details"):

    keywords = ["expire", "expiring", "going bad", "waste"]
    if any(word in prompt.lower() for word in keywords):
        enhanced_prompt = f"Priority: Use expiring ingredients. {prompt}"
    else:
        enhanced_prompt = prompt

    final_prompt = f"""
{enhanced_prompt}

Instructions:
- Use recipe table format
- Ask for ingredients and budget
- Suggest only missing items
- Use previous user preferences
"""

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="👨‍🍳"):
        with st.spinner("Processing your kitchen plan..."):

            history = [
                {
                    "role": "model" if m["role"] == "assistant" else "user",
                    "parts": [{"text": m["content"]}]
                }
                for m in st.session_state.messages[:-1]
            ]

            chat = model.start_chat(history=history)

            try:
                response = chat.send_message(final_prompt)
                reply = response.text

                st.markdown(reply)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": reply
                })

                save_data(st.session_state.messages)

            except Exception as e:
                st.error(f"Error: {e}")