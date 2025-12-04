import requests
import json

# API Shopify
SHOPIFY_API_KEY = ''
SHOPIFY_PASSWORD = ''
SHOPIFY_STORE_NAME = ''

# API Notion
NOTION_API_TOKEN = ''
NOTION_DATABASE_ID = ''
NOTION_SALES_TOTAL_PAGE_ID = ''

# Headers 
notion_headers = {
    "Authorization": f"Bearer {NOTION_API_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

# Funzione per ottenere ordini da Shopify
def get_shopify_orders():
    base_url = f"https://{SHOPIFY_API_KEY}:{SHOPIFY_PASSWORD}@{SHOPIFY_STORE_NAME}.myshopify.com/admin/api/2023-01/orders.json"
    params = {
        "limit": 250,
        "status": "any"
    }
    all_orders = []
    while True:
        response = requests.get(base_url, params=params)
        if response.status_code == 200:
            orders = response.json().get("orders", [])
            all_orders.extend(orders)
            if len(orders) < params["limit"]:
                break
            params["page_info"] = response.links.get("next", {}).get("url", None)
            if not params["page_info"]:
                break
        else:
            print(f"Errore nella richiesta: {response.status_code} - {response.text}")
            break
    return all_orders

# Funzione per controllare se l'ordine esiste già nel database di Notion
def check_order_exists_in_notion(order_number):
    search_url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query"
    search_payload = {
        "filter": {
            "property": "Order ID",
            "title": {
                "equals": str(order_number)
            }
        }
    }
    response = requests.post(search_url, headers=notion_headers, data=json.dumps(search_payload))
    if response.status_code == 200:
        results = response.json().get('results', [])
        return len(results) > 0
    else:
        print(f"Errore nella ricerca dell'ordine: {response.status_code} - {response.text}")
        return False

def get_existing_notion_orders():
    notion_url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query"
    response = requests.post(notion_url, headers=notion_headers)
    existing_orders = {}

    if response.status_code == 200:
        results = response.json().get("results", [])
        for result in results:

            if 'Order ID' in result['properties']:
                order_id = result['properties']['Order ID']['title'][0]['text']['content']
                existing_orders[order_id] = result['id']  # Store order ID and Notion page ID
            else:
                print(f"Property 'Order ID' not found in result: {result}")
    else:
        print(f"Errore nel recupero degli ordini esistenti da Notion: {response.status_code} - {response.text}")

    return existing_orders

# Funzione per creare una pagina su Notion
def create_notion_page(order):
    order_id = order['id']
    order_number = order.get('order_number', 'Non disponibile')
    total_price = order['total_price']
    order_date = order.get('created_at', 'Data non disponibile')

    # Estrai indirizzo di spedizione con provincia inclusa, se disponibile
    shipping_address_str = 'Indirizzo non disponibile'
    if 'shipping_address' in order and order['shipping_address']:
        shipping_address = order['shipping_address']
        city = shipping_address.get('city', '')
        country = shipping_address.get('country', '')
        province = shipping_address.get('province', '')
        # Costruisci il campo shipping_address_str includendo la provincia
        shipping_address_str = f"{city}, {province}, {country}".strip(", ")

    # Calcola il numero totale di pezzi e i titoli dei prodotti
    total_quantity = sum(item.get('quantity', 0) for item in order.get('line_items', []))
    product_titles = [item.get('name', '') for item in order.get('line_items', [])]
    shipping_cost = 4.90 if total_quantity >= 3 else 2.90

    # Dati per Notion
    notion_data = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            "Order ID": {
                "title": [
                    {
                        "text": {
                            "content": str(order_number)
                        }
                    }
                ]
            },
            "Total Price": {
                "number": float(total_price)
            },
            "Order Date": {
                "date": {
                    "start": order_date
                }
            },
            "Shipping Address": {
                "rich_text": [
                    {
                        "text": {
                            "content": shipping_address_str
                        }
                    }
                ]
            },
            "Total Pieces": {
                "number": total_quantity
            },
            "Product Titles": {
                "rich_text": [
                    {
                        "text": {
                            "content": ', '.join(product_titles)
                        }
                    }
                ]
            },
            "Shipping Cost": {
                "number": shipping_cost
            }
        }
    }

    # Invio della richiesta POST a Notion
    notion_url = "https://api.notion.com/v1/pages"
    response = requests.post(notion_url, headers=notion_headers, data=json.dumps(notion_data))

    if response.status_code == 200:
        print(f"Pagina creata per l'ordine {order_id} su Notion.")
    else:
        print(f"Errore nella creazione della pagina Notion per l'ordine {order_id}: {response.status_code} - {response.text}")

# Funzione per aggiornare un valore numerico su Notion
def update_notion_value(page_id, property_name, value):
    notion_data = {
        "properties": {
            property_name: {
                "number": value
            }
        }
    }
    notion_url = f"https://api.notion.com/v1/pages/{page_id}"
    response = requests.patch(notion_url, headers=notion_headers, json=notion_data)
    if response.status_code == 200:
        print(f"{property_name} aggiornato per la pagina con ID {page_id}.")
    else:
        print(f"Errore nell'aggiornamento di {property_name} per la pagina {page_id}: {response.status_code} - {response.text}")


# Funzione per sincronizzare gli ordini da Shopify a Notion e stampare l'indirizzo di spedizione
def sync_shopify_orders_to_notion():
    orders = get_shopify_orders()
    total_sales = 0
    total_shipping_cost = 0

    existing_orders = get_existing_notion_orders()  # Recupera gli ordini esistenti da Notion

    if orders:
        print(f"Numero di ordini trovati: {len(orders)}")
        for order in orders:
            order_number = str(order.get('order_number', 'Non disponibile'))
            total_price = float(order['total_price'])
            total_sales += total_price

            # Calcola il costo di spedizione per questo ordine
            total_quantity = sum(item.get('quantity', 0) for item in order.get('line_items', []))
            shipping_cost = 4.90 if total_quantity >= 3 else 2.90
            total_shipping_cost += shipping_cost

            # Controlla se l'ordine esiste già in Notion
            if order_number not in existing_orders:
                create_notion_page(order)
            else:
                print(f"L'ordine {order_number} esiste già in Notion.")

        # Aggiorna i valori su Notion
        update_notion_value(NOTION_SALES_TOTAL_PAGE_ID, "Totale Vendite", round(total_sales, 2))
        update_notion_value(NOTION_SALES_TOTAL_PAGE_ID, "Totale Spedizione", round(total_shipping_cost, 2))
    else:
        print("Nessun ordine da sincronizzare.")


# Esegui la sincronizzazione
sync_shopify_orders_to_notion()
