import os
import google.generativeai as genai
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT, get_question_generation_prompt

# --- Configuration ---

def configure_api():
    """
    Loads the .env file and configures the Gemini API key.
    """
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found. Make sure it's set in your .env file.")
    genai.configure(api_key=api_key)

# --- Chat Functionality ---

def initialize_chat():
    """
    Initializes and returns a new chat session with the system prompt.
    """
    # Initialize the model with the system prompt
    model = genai.GenerativeModel(
        model_name="gemini-pro",
        system_instruction=SYSTEM_PROMPT
    )
    
    # Start a new chat session
    chat = model.start_chat(history=[])
    return chat

def get_chat_response(chat_session, prompt):
    """
    Sends a user prompt to the chat session and returns the model's response.

    Args:
        chat_session: The active chat session object (from initialize_chat).
        prompt: The user's message.

    Returns:
        A string containing the model's text response.
    """
    try:
        response = chat_session.send_message(prompt)
        return response.text
    except Exception as e:
        print(f"Error getting chat response: {e}")
        # A simple fallback in case of API errors or safety blocks
        return "I'm sorry, I'm having trouble responding right now. Let's try that again."

# --- Specialized Function ---

def generate_tech_questions(tech_stack, years_experience, desired_position):
    """
    Makes a separate, one-time call to the LLM to generate technical questions.
    This does NOT use the main chat history or system prompt.
    """
    try:
        # Use a model instance just for this task
        model = genai.GenerativeModel(model_name="gemini-pro")
        
        # 1. Create the specific prompt
        prompt = get_question_generation_prompt(tech_stack, years_experience, desired_position)
        
        # 2. Generate the content
        response = model.generate_content(prompt)
        
        # 3. Return the clean text
        return response.text
    except Exception as e:
        print(f"Error generating tech questions: {e}")
        return "I'm sorry, I couldn't generate the technical questions. Please try specifying your tech stack again."
