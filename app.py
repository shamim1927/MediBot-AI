
import streamlit as st

from utils.medical_safety import (
    MEDICAL_DISCLAIMER,
    check_emergency
)

from utils.knowledge_retrieval import search_knowledge


# PAGE CONFIGURATION
st.set_page_config(
    page_title="MediBot AI",
    page_icon="🩺",
    layout="centered"
)


# APP HEADER
st.title("🩺 MediBot AI")
st.caption("Your AI-powered medical information assistant")

st.warning(MEDICAL_DISCLAIMER)

st.info(
    "This cloud demonstration retrieves information "
    "from the project's local medical knowledge database. "
    "AI-generated answers using Qwen are available in "
    "the local version."
)


# CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []


# DISPLAY PREVIOUS MESSAGES
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# USER INPUT
user_question = st.chat_input("Ask your medical question...")


# PROCESS QUESTION
if user_question:

    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.write(user_question)

    # EMERGENCY CHECK
    if check_emergency(user_question):

        emergency_response = (
            "⚠️ Possible emergency detected!\n\n"
            "Please contact local emergency services "
            "or visit the nearest emergency department "
            "immediately.\n\n"
            "Do not wait for an AI response."
        )

        with st.chat_message("assistant"):
            st.error(emergency_response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": emergency_response
        })

    else:

        # SEARCH MEDICAL KNOWLEDGE
        try:
            with st.spinner("Searching medical knowledge..."):
                knowledge_context = search_knowledge(
                    user_question,
                    top_k=3
                )

            no_knowledge = (
                knowledge_context.startswith(
                    "No medical documents found."
                )
                or knowledge_context.startswith(
                    "No relevant information found"
                )
            )

            if no_knowledge:
                assistant_response = (
                    "I couldn't find relevant information "
                    "in my medical knowledge database.\n\n"
                    "I don't want to provide unsupported "
                    "medical information. Please consult "
                    "a qualified healthcare professional."
                )

            else:
                assistant_response = (
                    "📚 **Relevant information from the "
                    "medical knowledge database:**\n\n"
                    + knowledge_context
                )

            with st.chat_message("assistant"):
                st.write(assistant_response)

            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_response
            })

        except Exception:
            st.error(
                "Sorry, the medical knowledge database "
                "could not be searched."
            )


# CLEAR CHAT
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()


# FOOTER
st.divider()

st.caption(
    "MediBot AI | Educational medical information only. "
    "Not a clinically validated medical device."
)
