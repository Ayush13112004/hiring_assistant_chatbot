
import streamlit as st
import time
import chatbot_logic as logic
import prompts

# --- 1. Page Configuration & API Setup ---

# Set the page configuration
st.set_page_config(page_title="TalentScout Assistant", page_icon="🤖")

# Set the title of the Streamlit app
st.title("🤖 TalentScout Hiring Assistant")

# Run the API configuration function from chatbot_logic
try:
    logic.configure_api()
except ValueError as e:
    st.error(f"API Key Error: {e}")
    st.stop()

# --- 2. Initialize Session State ---

if "stage" not in st.session_state:
    # This 'stage' variable controls the entire conversation flow
    st.session_state.stage = "GREETING"
    
if "candidate_info" not in st.session_state:
    # A dictionary to store all the collected data
    st.session_state.candidate_info = {}

if "messages" not in st.session_state:
    # Initialize the chat history with the bot's greeting
    st.session_state.messages = [
        {"role": "assistant", "content": prompts.GREETING_MESSAGE}
    ]

# --- 3. Display Chat History ---

# Loop through and display all previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 4. Main Application Logic ---

# Get user input from the chat box
if user_input := st.chat_input("Your response..."):
    
    # --- A. Handle User Input ---
    
    # Add user's message to history and display it
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # --- B. Handle Conversation Exit ---

    # Check for conversation-ending keywords
    if user_input.lower() in ["bye", "exit", "quit", "stop"]:
        with st.chat_message("assistant"):
            st.markdown(prompts.CLOSING_MESSAGE)
        st.session_state.messages.append({"role": "assistant", "content": prompts.CLOSING_MESSAGE})
        st.session_state.stage = "COMPLETE" # End the session
    
    # --- C. Main Conversation State Machine ---
    
    # Only proceed if the conversation is not complete
    if st.session_state.stage != "COMPLETE":
        
        # Use a spinner to show the bot is "thinking"
        with st.spinner("Thinking..."):
            time.sleep(0.5) # A small delay to feel more natural
            
            # This is the state machine. It checks the 'stage' and reacts.
            try:
                # --- STAGE 1: Get Name ---
                if st.session_state.stage == "GREETING" or st.session_state.stage == "GET_NAME":
                    st.session_state.candidate_info['name'] = user_input
                    bot_response = "Got it. What's your **email address**?"
                    st.session_state.stage = "GET_EMAIL"

                # --- STAGE 2: Get Email ---
                elif st.session_state.stage == "GET_EMAIL":
                    st.session_state.candidate_info['email'] = user_input
                    bot_response = "Thank you. What's your **phone number**?"
                    st.session_state.stage = "GET_PHONE"

                # --- STAGE 3: Get Phone ---
                elif st.session_state.stage == "GET_PHONE":
                    st.session_state.candidate_info['phone'] = user_input
                    bot_response = "Great. How many **years of professional experience** do you have?"
                    st.session_state.stage = "GET_YEARS_EXPERIENCE"

                # --- STAGE 4: Get Experience ---
                elif st.session_state.stage == "GET_YEARS_EXPERIENCE":
                    st.session_state.candidate_info['years_experience'] = user_input
                    bot_response = "What **desired position(s)** are you applying for?"
                    st.session_state.stage = "GET_POSITION"

                # --- STAGE 5: Get Position ---
                elif st.session_state.stage == "GET_POSITION":
                    st.session_state.candidate_info['position'] = user_input
                    bot_response = "What is your **current location**? (e.g., City, Country)"
                    st.session_state.stage = "GET_LOCATION"

                # --- STAGE 6: Get Location ---
                elif st.session_state.stage == "GET_LOCATION":
                    st.session_state.candidate_info['location'] = user_input
                    bot_response = "Lastly, please list your **primary tech stack**. (e.g., Python, React, Node.js, SQL)"
                    st.session_state.stage = "GET_TECH_STACK"

                # --- STAGE 7: Get Tech Stack & Generate Questions ---
                elif st.session_state.stage == "GET_TECH_STACK":
                    st.session_state.candidate_info['tech_stack'] = user_input
                    
                    # --- This is the key LLM call for question generation ---
                    with st.spinner("Analyzing your tech stack and generating questions... This may take a moment."):
                        questions = logic.generate_tech_questions(
                            tech_stack=st.session_state.candidate_info['tech_stack'],
                            years_experience=st.session_state.candidate_info['years_experience'],
                            desired_position=st.session_state.candidate_info['position']
                        )
                    
                    st.session_state.tech_questions = questions # Save questions for context
                    bot_response = (
                        f"Thank you. Here are a few technical questions based on your stack:\n\n"
                        f"**{questions}**\n\n"
                        f"Please provide your answers to these questions."
                    )
                    st.session_state.stage = "GET_TECH_ANSWERS"

                # --- STAGE 8: Get Tech Answers & End ---
                elif st.session_state.stage == "GET_TECH_ANSWERS":
                    st.session_state.candidate_info['tech_answers'] = user_input
                    bot_response = prompts.CLOSING_MESSAGE
                    st.session_state.stage = "COMPLETE" # End the conversation
                    
                    # For demonstration: print the final collected data to the terminal
                    print("--- FINAL CANDIDATE DATA ---")
                    print(st.session_state.candidate_info)
                    print("-------------------------------")

            except Exception as e:
                # General error handling
                print(f"An error occurred: {e}")
                bot_response = prompts.FALLBACK_MESSAGE
            
            # --- D. Display Bot's Response ---
            
            # Add the bot's response to history and display it
            st.session_state.messages.append({"role": "assistant", "content": bot_response})
            with st.chat_message("assistant"):
                st.markdown(bot_response)

# --- 5. Handle Completed Conversation ---

# If the conversation is over, disable the chat input
if st.session_state.stage == "COMPLETE":
    st.chat_input(disabled=True, placeholder="This chat session has ended.")