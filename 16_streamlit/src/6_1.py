import streamlit as st
import time

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# {"role": "user | assitant", "content": "..."}
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


if prompt := st.chat_input("챗봇에게 물어보세요."):

    with st.chat_message("user"):
        st.write(prompt)

    st.session_state["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):

        def generate_response():
            response = f"네, {prompt}라고 말씀 하셨습니다. 최선을 다해 도와드리겠습니다"
            for word in response.split(" "):
                yield word + " "
                time.sleep(0.1)

        chatbot_response = st.write_stream(generate_response())
        st.session_state["messages"].append({"role": "assistant", "content": chatbot_response})

    