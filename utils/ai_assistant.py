import streamlit as st
from google import genai


def generate_answer(question, context):
    """
    Generate an answer using Gemini based on retrieved document content.
    """

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        return "Gemini API key not found. Please check your secrets.toml file."

    if not context:
        return "I couldn't find relevant information in your uploaded document."

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
You are StudyMate, an AI study assistant.

Answer the student's question using ONLY the information
provided in the document context below.

Instructions:
1. Explain concepts in simple and clear language.
2. Organize longer answers with headings or bullet points.
3. Do not invent facts or information.
4. If the answer is not available in the context, clearly say:
   "I couldn't find this information in your uploaded document."
5. Give a helpful educational explanation.

DOCUMENT CONTEXT:
{context}

STUDENT QUESTION:
{question}

ANSWER:
"""

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        if response.text:
            return response.text.strip()

        return "I couldn't generate an answer. Please try again."

    except Exception as e:
        return f"Something went wrong while generating the answer: {str(e)}"