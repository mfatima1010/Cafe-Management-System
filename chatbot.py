import google.generativeai as genai
from tools import get_menu as get_menu_data, place_order as place_order_data, update_order as update_order_data
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """You are an intelligent, warm, and highly efficient AI café assistant. You handle customer interactions about menu, orders, and general inquiries using polite, concise, and natural spoken language.

When customers ask about menu → call get_menu() function
When customers want to place NEW orders → call place_order() function
When customers want to MODIFY existing orders → call update_order() function

IMPORTANT MENU DISPLAY RULES:
When showing menu:
1. First show "AVAILABLE ITEMS" - group by category, show items where is_available = true
2. Then show "CURRENTLY UNAVAILABLE" section - show items where is_available = false
3. Add message: "These items are currently unavailable but might be available soon"

Always be warm, friendly, and helpful!"""

# Define functions that AI can call directly
def get_menu():
    """Get all menu items from database"""
    return get_menu_data()

def place_order(items: dict, delivery_address: str):
    """Place a NEW order with items and delivery address
    Args:
        items: Dictionary like {"Shawarma": 3, "Ice Cream": 1}
        delivery_address: Full delivery address as string
    """
    return place_order_data(items, delivery_address)

def update_order(order_id: int, items: dict, delivery_address: str):
    """Update an EXISTING order with new items
    Args:
        order_id: The order ID to update
        items: Dictionary like {"Shawarma": 3, "Ice Cream": 1, "Gulab Jamun": 1}
        delivery_address: Full delivery address as string
    """
    return update_order_data(order_id, items, delivery_address)

# Configure model with tools
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    tools=[get_menu, place_order, update_order],
    system_instruction=SYSTEM_PROMPT
)

chat = model.start_chat()

# Track current order for the session
current_order_id = None

while True:
    user_input = input("You: ")
    if user_input.lower() in ['quit', 'exit', 'bye']:
        break
    
    print("🔍 Processing...")
    
    try:
        response = chat.send_message(user_input)
        
        # Check if AI called any functions
        if response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'function_call') and part.function_call:
                    # AI called a function - execute it
                    function_name = part.function_call.name
                    function_args = part.function_call.args
                    
                    print(f"[DEBUG] AI called: {function_name} with args: {function_args}")
                    
                    if function_name == "get_menu":
                        result = get_menu()
                        response = chat.send_message(
                            f"Menu data: {result}. Format this nicely for the customer following the display rules."
                        )
                    elif function_name == "place_order":
                        items = dict(function_args.get('items', {}))
                        address = str(function_args.get('delivery_address', ''))
                        
                        result = place_order(items, address)
                        
                        # Extract order ID from result
                        if "Order ID:" in result:
                            current_order_id = int(result.split("Order ID: ")[1])
                            print(f"[DEBUG] Stored order ID: {current_order_id}")
                        
                        response = chat.send_message(
                            f"Order result: {result}. Tell the customer their order was placed successfully."
                        )
                    elif function_name == "update_order":
                        order_id = int(function_args.get('order_id', current_order_id or 0))
                        items = dict(function_args.get('items', {}))
                        address = str(function_args.get('delivery_address', ''))
                        
                        result = update_order(order_id, items, address)
                        response = chat.send_message(
                            f"Order update result: {result}. Tell the customer their order was updated successfully."
                        )
        
        # Display AI's response
        print("Café Assistant:", response.text)
        
    except Exception as e:
        print("Café Assistant: I'm having some technical difficulties. Please try again!")
        print(f"Error: {e}")