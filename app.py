import utils.session
import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv



if "api_url" not in st.session_state:
    load_dotenv()
    st.session_state.api_url = os.getenv("API_URL")

# Configure the page
st.set_page_config(
    page_title="Blood Supply Portal",
)


GREETING_RESPONSES = [
    "Hello! How can I help you with the blood supply portal today?",
    "Hi there! What would you like to know about orders status?",
    "Greetings! I'm here to assist with blood supply management. What do you need?",
    "Hello! I can help with U, What would you like to do?"
]

ROLE_WELCOME = {
    "hospital_staff": "Welcome, hospital staff! You can view order status and analyse History.",
    "blood_bank_staff": "Welcome, blood bank staff!  You can view order status and analyse History.",
    "delivery_personnel": "Welcome, delivery personnel! You can view assigned deliveries and update delivery statuses.",
    "admin": "Welcome, administrator! You have access to all system functions and reports."
}

SUGGESTED_ACTIONS = {
    "hospital_staff": {"order":["Order_Status", "Pending_Orders", "Approved_Orders",'Rejected_Orders'],"blood":["Group_By_Blood","Order_By_BloodBank"],"bill":["Billing_Overview","Cost_By_Blood_Component","Billing_By_Company"]},
    "blood_bank_staff":  {"order":["Order_Status", "Pending_Orders", "Approved_Orders",'Rejected_Orders'],"blood":["Find_Order_By_Blood_Group","Find_Order_By_BloodBank"],"bill":["Billing_Overview","Cost_By_Blood_Component","Billing_By_Company"]},
    "delivery_personnel": {"delivery":["View deliveries", "Update delivery statuses", "shortest delivery distance"]},
    "admin": {"analytics":["Frequent_blood_requests", "View_weekly_reports"]}
}

# Sample response patterns for different actions
SAMPLE_RESPONSES = {
    "Place an order": {
        "content": "To place a new blood order, please provide the following details:\n- Blood type(s) needed\n- Quantity for each type\n- Priority level (Normal/Urgent/Emergency)\n- Delivery timeframe",
        "suggested_actions": ["A+ (2 units)", "O- (Emergency)", "Check inventory first"]
    },
    "Track deliveries": {
        "content": "Here are your recent delivery statuses:\n1. Order #12345: In transit, ETA 2:30 PM\n2. Order #12346: Delivered at 10:15 AM\n3. Order #12347: Processing, estimated dispatch at 3:00 PM",
        "suggested_actions": ["View order #12345", "Report delivery issue", "New order"]
    },
    "View reports": {
        "content": "Available reports:\n- Blood usage this week: 127 units\n- Most requested: O- (32 units)\n- Critical shortage: AB+ (only 3 units available)\n- Upcoming expiration: 5 units of A+ expiring in 2 days",
        "suggested_actions": ["Download full report", "Set inventory alert", "Place order"]
    },
    "Process blood requests": {
        "content": "Pending requests:\n1. City Hospital: 5 units O-, 3 units B+ (Urgent)\n2. Community Clinic: 2 units A+, 1 unit AB+ (Normal)\n3. Memorial Hospital: 10 units various (Emergency - accident scene)",
        "suggested_actions": ["Approve City Hospital", "Approve all", "Check inventory"]
    },
    "View inventory": {
        "content": "Current blood inventory:\n- A+: 45 units\n- A-: 15 units\n- B+: 30 units\n- B-: 12 units\n- AB+: 8 units\n- AB-: 5 units\n- O+: 50 units\n- O-: 22 units",
        "suggested_actions": ["Check expiring soon", "Update inventory", "Set alerts"]
    },
    "View assigned deliveries": {
        "content": "Your assigned deliveries for today:\n1. 10:30 AM: Memorial Hospital (3 units, O-) - COMPLETED\n2. 1:45 PM: City Hospital (5 units, various) - IN TRANSIT\n3. 4:00 PM: Community Clinic (2 units, A+) - PENDING",
        "suggested_actions": ["Update status", "Get directions", "Contact hospital"]
    },
    "Update delivery statuses": {
        "content": "Please select a delivery to update:",
        "suggested_actions": ["City Hospital - Delivered", "Community Clinic - In Transit", "Report delay"]
    }
}

def api_connect():
    try:
        # response = requests.get("http://127.0.0.1:8000/", timeout=2)
        response = requests.get(st.session_state.api_url, timeout=2)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def process_message(message):
    """Process user messages and return appropriate responses with suggested actions.
    In the future, this will connect to a backend API to get real responses.
    """
    try:
        # api_url = "http://127.0.0.1:8000/chat"
        api_url=st.session_state.api_url+"chat"
        headers = {
            "Content-Type": "application/json"
        }
        payload = {
            "message": message,
            "user_role": st.session_state.user_role  }
        
        response = requests.post(
            api_url,
            headers=headers,
            data=json.dumps(payload),
            timeout=40
        )
        # print(response.status_code)
        if response.status_code == 200:
            result = response.json()
            return {
                "content": result["Response"],
                "suggested_actions": result.get("suggested_actions", SUGGESTED_ACTIONS[st.session_state.user_role])
            }
        else:
            # If API fails, fall back to a default response
            return {
                "content": "I'm having trouble connecting to the blood portal system. Please try again later.",
                
                "message": message
            }
        # "suggested_actions": {"Try again": ["Try again"]},
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return {
            "content": "Sorry, there was an error processing your request.",
            
        }
    # "suggested_actions": {"Try again": ["Try again"]}

# Initialize session state variables
if "messages" not in st.session_state:
    st.session_state.messages = {
        "hospital_staff": [],
        "blood_bank_staff": [],
        "delivery_personnel": [],
        "admin": []
    }


if "user_role" not in st.session_state:
    st.session_state.user_role = "hospital_staff"

if "action_clicked" not in st.session_state:
    st.session_state.action_clicked = False

# Sidebar configuration
with st.sidebar:
    st.title("Blood Supply Portal")
    st.write("---")
    
    # Role selection
    previous_role = st.session_state.user_role
    st.session_state.user_role = st.selectbox(
        "Select Your Role",
        ["hospital_staff", "blood_bank_staff", "delivery_personnel", "admin"]
    )
    
    # Reset messages if role changes
    if previous_role != st.session_state.user_role and st.session_state.user_role:
        st.session_state.messages[st.session_state.user_role] = []
    
    st.write("---")
    st.write("API Status:", "🟢 Connected" if api_connect() else "🔴 Not connected")

# Main chat interface
st.title("Blood Supply Portal Chatbot")
st.write("---")

# Display welcome message if no messages exist for the current role
if not st.session_state.messages[st.session_state.user_role]:
    welcome_msg = {
        "role": "assistant", 
        "content": ROLE_WELCOME[st.session_state.user_role],
        "suggested_actions": SUGGESTED_ACTIONS[st.session_state.user_role]
    }
    st.session_state.messages[st.session_state.user_role].append(welcome_msg)

# Display chat history
for idx, message in enumerate(st.session_state.messages[st.session_state.user_role]):
    with st.chat_message(message["role"]):
        st.write(message["content"])


msg = st.session_state.messages[st.session_state.user_role][-1]

if msg["role"] == "assistant" and "suggested_actions" in msg and msg["suggested_actions"]:
    actions = []
    
    # Handle both dictionary and list formats for suggested_actions
    if isinstance(msg["suggested_actions"], dict):
        # Try to find actions based on categories mentioned in the message
        for action_category in msg["suggested_actions"].keys():
            if action_category in msg["content"]:
                actions = msg["suggested_actions"][action_category]
                break
        
        # If no matching category found, use the first category's actions
        if not actions and msg["suggested_actions"]:
            actions = msg["suggested_actions"][list(msg["suggested_actions"].keys())[0]]
    else:
        # If suggested_actions is already a list
        actions = msg["suggested_actions"]
    
    # Display action buttons
    if actions:
        cols = st.columns(len(actions))
        for i, action in enumerate(actions):
            button_key = f"{action}_{i}"
            if cols[i].button(action.replace("_", " "), key=button_key):
                st.session_state.messages[st.session_state.user_role].append({"role": "user", "content": action})
                st.session_state.action_clicked = True
# Handle user input
prompt = st.chat_input("How can I help you today?")

if prompt:
    # Add user message to chat history
    st.session_state.messages[st.session_state.user_role].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    # Process and display assistant response
    response_obj = process_message(prompt)
    # st.write(response_obj["content"])
    
    # Add assistant response to chat history
    st.session_state.messages[st.session_state.user_role].append({
        "role": "assistant", 
        "content": response_obj["content"],
        "suggested_actions": response_obj.get("suggested_actions", [])
    })
    
    st.rerun()  # Rerun to show the new messages

# Handle action button clicks
if st.session_state.action_clicked:
    st.session_state.action_clicked = False
    latest_message = st.session_state.messages[st.session_state.user_role][-1]["content"]
    
    # Process the action as a message
    response_obj = process_message(latest_message)
    
    # Add assistant response to chat history
    st.session_state.messages[st.session_state.user_role].append({
        "role": "assistant", 
        "content": response_obj["content"],
        "suggested_actions": response_obj.get("suggested_actions", [])
    })
    
    st.rerun()  # Rerun to show the new response