# Requirements Document

## Introduction

A RESTful coffee shop order management API that enables customers to browse a menu, place orders with customizable variations, and allows managers to manage order status transitions. The system integrates with external payment and notification services, enforces role-based access control via JWT authentication, and maintains a product catalog with configurable pricing.

## Glossary

- **API**: The RESTful coffee shop order management application
- **Customer**: A user with limited access who can browse the menu and place orders
- **Manager**: A user with full access who can perform all actions including order status updates
- **Order**: A collection of one or more order items placed by a customer, with a status and total price
- **Order_Item**: A single product with a selected variation within an order
- **Product**: A menu item available for purchase (e.g., Latte, Espresso, Donuts)
- **Variation**: A customization option for a product that may affect the price (e.g., Pumpkin Spice, Double Shot)
- **Base_Price**: The starting price of a product before any variation price changes
- **Price_Change**: The additional cost added to the base price for a specific variation
- **Order_Status**: One of four sequential states an order can be in: Waiting, Preparation, Ready, Delivered
- **Payment_Service**: The external service at POST https://challenge.trio.dev/api/v1/payment that processes payments
- **Notification_Service**: The external service at POST https://challenge.trio.dev/api/v1/notification that sends status notifications
- **JWT**: JSON Web Token used for authentication, containing the user role in its payload
- **Catalog**: The complete set of products, their variations, and associated pricing

## Requirements

### Requirement 1: JWT Authentication

**User Story:** As a system administrator, I want all API requests to be authenticated via JWT, so that only authorized users can access the system and actions are restricted by role.

#### Acceptance Criteria

1. WHEN a request is received without a valid JWT, THE API SHALL return a 401 Unauthorized response
2. WHEN a valid JWT is provided, THE API SHALL extract the user role from the JWT payload
3. THE API SHALL support two roles: Customer and Manager
4. WHEN a Customer attempts a Manager-only action, THE API SHALL return a 403 Forbidden response
5. THE API SHALL authenticate all endpoints except those explicitly marked as public

### Requirement 2: View Menu

**User Story:** As a customer, I want to view the complete menu with all products, variations, and pricing, so that I can decide what to order.

#### Acceptance Criteria

1. WHEN a GET request is made to /menu, THE API SHALL return the complete list of products
2. THE API SHALL include the base price for each product in the menu response
3. THE API SHALL include all available variations for each product in the menu response
4. THE API SHALL include the price change for each variation in the menu response
5. THE API SHALL return the menu in the following catalog structure:

| Product | Base Price | Variation | Price Change |
|---------|-----------|-----------|-------------|
| Latte | $4.00 | Pumpkin Spice | +$0.50 |
| Latte | $4.00 | Vanilla | +$0.30 |
| Latte | $4.00 | Hazelnut | +$0.40 |
| Espresso | $2.50 | Single Shot | +$0.00 |
| Espresso | $2.50 | Double Shot | +$1.00 |
| Macchiato | $4.00 | Caramel | +$0.50 |
| Macchiato | $4.00 | Vanilla | +$0.30 |
| Iced Coffee | $3.50 | Regular | +$0.00 |
| Iced Coffee | $3.50 | Sweetened | +$0.30 |
| Iced Coffee | $3.50 | Extra Ice | +$0.20 |
| Donuts | $2.00 | Glazed | +$0.00 |
| Donuts | $2.00 | Jelly | +$0.30 |
| Donuts | $2.00 | Boston Cream | +$0.50 |

### Requirement 3: Place a New Order

**User Story:** As a customer, I want to place an order with one or more products and their variations, so that I can purchase items from the coffee shop.

#### Acceptance Criteria

1. WHEN a POST request is made to /orders with a list of products and variations, THE API SHALL calculate the total price as the sum of (base price + price change) for each order item
2. WHEN the total price is calculated, THE API SHALL send a payment request to the Payment_Service with the payload {"value": TOTAL_AMOUNT}
3. THE API SHALL display the full Payment_Service response in the terminal
4. WHEN the Payment_Service returns a successful response, THE API SHALL create the order with status Waiting
5. IF the Payment_Service returns a failure response, THEN THE API SHALL return an appropriate error response without creating the order
6. WHEN an order is successfully created, THE API SHALL return the order details including all items, variations, individual prices, total price, status, and creation timestamp
7. WHEN a request contains a product or variation not in the Catalog, THE API SHALL return a 400 Bad Request response with a descriptive error message

### Requirement 4: View Order Details

**User Story:** As a user, I want to view the details of a specific order, so that I can check its contents and current status.

#### Acceptance Criteria

1. WHEN a GET request is made to /orders/{id}, THE API SHALL return the full order information
2. THE API SHALL include all ordered items and their selected variations in the response
3. THE API SHALL include the individual price for each order item in the response
4. THE API SHALL include the total order price in the response
5. THE API SHALL include the current order status in the response
6. THE API SHALL include the order creation timestamp in the response
7. IF a GET request is made to /orders/{id} with a non-existent order ID, THEN THE API SHALL return a 404 Not Found response

### Requirement 5: Update Order Status

**User Story:** As a manager, I want to update the status of an order following the defined sequence, so that customers and staff can track order progress.

#### Acceptance Criteria

1. WHEN a PATCH request is made to /orders/{id}/status by a Manager, THE API SHALL update the order status to the next status in the sequence
2. THE API SHALL enforce the strict status transition sequence: Waiting → Preparation → Ready → Delivered
3. IF a status update request attempts to skip a status or move backwards, THEN THE API SHALL return a 400 Bad Request response with a descriptive error message
4. WHEN a status is successfully updated, THE API SHALL send a notification to the Notification_Service with the payload {"status": "{ORDER_STATUS}"}
5. THE API SHALL display the full Notification_Service response in the terminal
6. WHEN a Customer attempts to update an order status, THE API SHALL return a 403 Forbidden response
7. IF a PATCH request is made to /orders/{id}/status with a non-existent order ID, THEN THE API SHALL return a 404 Not Found response
8. IF a status update is requested on an order already in Delivered status, THEN THE API SHALL return a 400 Bad Request response indicating the order is already completed

### Requirement 6: Order Price Calculation

**User Story:** As a customer, I want the order total to be accurately calculated based on the catalog pricing, so that I am charged the correct amount.

#### Acceptance Criteria

1. THE API SHALL calculate each order item price as Base_Price + Price_Change for the selected variation
2. THE API SHALL calculate the total order price as the sum of all individual order item prices
3. FOR ALL valid orders, parsing the order items and recalculating the total SHALL produce the same total price as stored (round-trip property)
4. WHEN an order contains multiple items, THE API SHALL calculate each item independently and sum the results

### Requirement 7: Input Validation

**User Story:** As a developer, I want the API to validate all inputs, so that invalid data does not corrupt the system state.

#### Acceptance Criteria

1. WHEN a POST /orders request is received with an empty items list, THE API SHALL return a 400 Bad Request response
2. WHEN a POST /orders request is received with a missing product field, THE API SHALL return a 400 Bad Request response with a descriptive error message
3. WHEN a POST /orders request is received with a missing variation field, THE API SHALL return a 400 Bad Request response with a descriptive error message
4. WHEN a request contains an invalid order ID format, THE API SHALL return a 400 Bad Request response
5. IF any required field is missing from the request body, THEN THE API SHALL return a 400 Bad Request response identifying the missing field

### Requirement 8: Error Response Format

**User Story:** As an API consumer, I want consistent error responses, so that I can programmatically handle errors.

#### Acceptance Criteria

1. THE API SHALL return error responses with a consistent JSON structure containing an error message field
2. WHEN an error occurs, THE API SHALL return the appropriate HTTP status code (400, 401, 403, 404, or 500)
3. IF an unexpected error occurs during request processing, THEN THE API SHALL return a 500 Internal Server Error response without exposing internal details
