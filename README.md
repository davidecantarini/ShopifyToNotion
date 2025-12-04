### Ecommerce data synchronization

Video Demo:  <https://youtube.com/shorts/sBxJ4Fd_QUk?feature=share>

Description: This Python script is designed to facilitate the seamless integration of Shopify order data with a Notion database, allowing for real-time tracking, analysis, and accessibility of sales information. 

### API Setup and Authentication

Shopify API Authentication: Uses SHOPIFY_API_KEY, SHOPIFY_PASSWORD, and SHOPIFY_STORE_NAME to connect with Shopify's API, which authenticates the script to retrieve order data.
Notion API Authentication: Defines NOTION_API_TOKEN, NOTION_DATABASE_ID, and NOTION_SALES_TOTAL_PAGE_ID to allow API access to the specific Notion workspace and database. This section includes headers needed for Notion API requests.

### Retrieve Orders from Shopify

get_shopify_orders(): Connects to Shopify’s API to fetch orders, supporting pagination to handle large datasets by retrieving up to 250 orders per request. It consolidates all orders into a single list, ensuring no order is missed.
Having Shopify order data consolidated in Notion allows for simplified, centralized access without needing to switch between platforms.

### Check for Existing Orders in Notion

check_order_exists_in_notion(order_number): Queries the Notion database to see if an order is already present, identified by Order ID to prevent duplicates. This verification saves processing time and storage space in Notion by avoiding redundant entries.

### Retrieve Existing Orders from Notion

get_existing_notion_orders(): Retrieves current orders stored in the Notion database and maps Shopify order_numbers to Notion page_ids, which allows for quick lookups and updates. This reduces API calls, making the script more efficient by referencing orders without querying Notion repeatedly.

### Create New Order Pages in Notion

create_notion_page(order): Adds a new order to Notion by extracting key details such as:
Order ID: Used as a unique identifier.
Total Price: Records the order amount for sales analysis.
Order Date: Tracks when the order was placed.
Shipping Address: Including city, province, and country for geographical insights.
Total Pieces and Product Titles: Records item count and names, valuable for inventory tracking and customer behavior analysis.
Shipping Cost: Adjusted based on item quantity for cost management.
Storing this information in Notion gives teams quick access to a snapshot of each order without needing to log into Shopify, making order management, customer support, and data analysis easier.

### Update Sales and Shipping Totals in Notion

update_notion_value(page_id, property_name, value): Updates specific numeric values like total sales and shipping costs on a designated Notion page (NOTION_SALES_TOTAL_PAGE_ID). This keeps cumulative data in a single place for easy reference.
By keeping a running total of sales and shipping costs, businesses can analyze financial data over time without manually updating values.

### Synchronization Process

sync_shopify_orders_to_notion(): Coordinates the entire sync process by:
Retrieving all Shopify orders.
Calculating cumulative totals for sales and shipping costs.
Checking for each order's existence in Notion, creating new pages if not already present.
Updating cumulative sales and shipping costs in Notion.
Why Syncing Shopify Data to Notion is Useful
Integrating Shopify order data into Notion centralizes business information, simplifying access, organization, and analysis:

Centralized Database: Notion provides a flexible and collaborative workspace, allowing multiple team members to view and edit order information simultaneously.
Enhanced Analytics: By tracking orders, sales, and shipping costs in one place, businesses can quickly calculate trends, optimize inventory, and make informed business decisions.
Real-Time Data Tracking: With Notion’s ability to display updates in real time, the integration makes it easy to stay on top of new orders, overall sales, and shipping costs without needing to check Shopify.
Improved Collaboration: Sales teams, support staff, and management can all access and update order data in Notion, facilitating a more collaborative and
