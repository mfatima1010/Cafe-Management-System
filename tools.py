from supabase import create_client
import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

def get_menu():
    """
    Get all menu items from the database (both available and unavailable)
    Returns complete menu data for the chatbot to organize
    """
    supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    result = supabase.table('menu_items').select('*').execute()
    return result.data

def place_order(items_dict, delivery_address):
    """
    Place order using simplified schema with item availability validation
    items_dict: {"Burger": 2, "Pizza": 1}
    delivery_address: "123 Main St"
    """
    supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    # Step 1: Validate all items are available
    unavailable_items = []
    not_found_items = []
    
    for item_name, quantity in items_dict.items():
        # Check if item exists and is available
        item_check = supabase.table('menu_items').select('item_name, is_available').ilike('item_name', f'%{item_name}%').execute()
        
        if not item_check.data:
            not_found_items.append(item_name)
        elif not item_check.data[0]['is_available']:
            unavailable_items.append(item_name)
    
    # Step 2: Return error if any items are unavailable or not found
    if not_found_items or unavailable_items:
        error_msg = []
        if not_found_items:
            error_msg.append(f"Items not found: {', '.join(not_found_items)}")
        if unavailable_items:
            error_msg.append(f"Items currently unavailable: {', '.join(unavailable_items)}")
        
        return f"Sorry! {' | '.join(error_msg)}. Please check our menu for available items."
    
    # Step 3: All items are available - place the order
    result = supabase.table('orders').insert({
        'items': items_dict,
        'delivery_address': delivery_address
    }).execute()
    
    return f"Order placed successfully! Order ID: {result.data[0]['order_id']}"

def update_order(order_id, items_dict, delivery_address):
    """
    Update an existing order by merging new items with existing items
    order_id: The ID of the order to update
    items_dict: {"Burger": 2, "Pizza": 1}
    delivery_address: "123 Main St"
    """
    supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    
    # Step 1: Get existing order
    existing_order = supabase.table('orders').select('items').eq('order_id', order_id).execute()
    
    if not existing_order.data:
        return f"Could not find order ID: {order_id}"
    
    existing_items = existing_order.data[0]['items']
    
    # Step 2: Validate all NEW items are available
    unavailable_items = []
    not_found_items = []
    
    for item_name, quantity in items_dict.items():
        item_check = supabase.table('menu_items').select('item_name, is_available').ilike('item_name', f'%{item_name}%').execute()
        
        if not item_check.data:
            not_found_items.append(item_name)
        elif not item_check.data[0]['is_available']:
            unavailable_items.append(item_name)
    
    # Step 3: Return error if any items are unavailable or not found
    if not_found_items or unavailable_items:
        error_msg = []
        if not_found_items:
            error_msg.append(f"Items not found: {', '.join(not_found_items)}")
        if unavailable_items:
            error_msg.append(f"Items currently unavailable: {', '.join(unavailable_items)}")
        
        return f"Sorry! {' | '.join(error_msg)}. Please check our menu for available items."
    
    # Step 4: Merge existing items with new items
    merged_items = existing_items.copy()
    for item_name, quantity in items_dict.items():
        if item_name in merged_items:
            merged_items[item_name] += quantity
        else:
            merged_items[item_name] = quantity
    
    # Step 5: Update the order with merged items
    result = supabase.table('orders').update({
        'items': merged_items,
        'delivery_address': delivery_address
    }).eq('order_id', order_id).execute()
    
    if result.data:
        return f"Order updated successfully! Order ID: {order_id}. Total items: {merged_items}"
    else:
        return f"Could not find order ID: {order_id}"

if __name__ == "__main__":
    print("Choose an option:")
    print("1. Get menu")
    print("2. Place order")
    
    choice = input("Enter choice (1 or 2): ")
    
    if choice == "1":
        menu = get_menu()
        print("Menu items:")
        for item in menu:
            print(f"- {item['item_name']} ({item['category']}) - ₹{item['price']} - Available: {item['is_available']}")
    elif choice == "2":
        items = {}
        while True:
            item_name = input("Enter item name (or 'done' to finish): ")
            if item_name.lower() == 'done':
                break
            quantity = int(input(f"Enter quantity for {item_name}: "))
            items[item_name] = quantity
        
        delivery_address = input("Enter delivery address: ")
        
        if items:
            order_result = place_order(items, delivery_address)
            print(order_result)
        else:
            print("No items added to order")
    else:
        print("Invalid choice")
