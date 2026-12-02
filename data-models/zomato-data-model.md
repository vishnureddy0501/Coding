# Zomato-like Food Delivery Data Model

> Source conversation: [Zomato Data Model](https://chatgpt.com/share/6b0da9ee-e998-83e8-8578-51ae324efbe4)
>
> This is an interview-oriented design for a Zomato-like system, not a description of Zomato's actual internal architecture.

## 1. What the model needs to support

The application has four main flows:

1. A customer discovers a nearby restaurant and reads its menu.
2. The customer builds a cart and places an order.
3. The system collects payment and assigns a delivery partner.
4. The customer tracks the order and can review it after delivery.

The model therefore needs data for customers, addresses, restaurants, menus, carts, orders, payments, deliveries, reviews, and coupons.

## 2. High-level relationship diagram

```mermaid
erDiagram
    USER ||--o{ ADDRESS : saves
    USER ||--o| CART : owns
    USER ||--o{ ORDER : places

    RESTAURANT ||--o{ MENU_CATEGORY : groups
    RESTAURANT ||--o{ MENU_ITEM : offers
    MENU_CATEGORY ||--o{ MENU_ITEM : contains
    RESTAURANT ||--o{ ORDER : fulfills

    CART ||--o{ CART_ITEM : contains
    MENU_ITEM ||--o{ CART_ITEM : selected_as

    ORDER ||--|{ ORDER_ITEM : snapshots
    ORDER ||--o{ PAYMENT : has_attempts
    ORDER ||--o{ ORDER_EVENT : records
    ORDER ||--o| DELIVERY : has_active
    ORDER ||--o| REVIEW : may_receive

    DELIVERY_PARTNER ||--o{ DELIVERY : completes
```

The central entity is `orders`. It connects the customer, restaurant, purchased items, payment attempts, delivery, status history, and optional review.

## 3. Collections

The examples use MongoDB-style documents. The same logical model can be implemented with relational tables in PostgreSQL.

### 3.1 Users

`users` stores customer identity and authentication data.

```javascript
{
  _id: ObjectId,
  name: "John",
  email: "john@example.com",
  phone: "+919876543210",
  passwordHash: "...",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

Email and phone should normally be unique. Only a password hash is stored; a plaintext password must never be persisted.

### 3.2 Addresses

`addresses` is separate because one user can save several delivery addresses.

```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  label: "Home",
  addressLine: "Street 1",
  city: "Hyderabad",
  state: "Telangana",
  pincode: "500001",
  location: {
    type: "Point",
    coordinates: [78.4867, 17.3850] // [longitude, latitude]
  },
  isDefault: true
}
```

The GeoJSON point helps calculate serviceability, distance, and delivery estimates. Only one address per user should be the default; that invariant must be enforced by the application or a suitable database constraint.

### 3.3 Restaurants

`restaurants` contains information needed for discovery and ordering.

```javascript
{
  _id: ObjectId,
  name: "Paradise",
  description: "Biryani restaurant",
  cuisines: ["Biryani", "Indian"],
  image: "restaurant-image-url",
  address: {
    city: "Hyderabad",
    area: "Secunderabad"
  },
  location: {
    type: "Point",
    coordinates: [78.4983, 17.4399]
  },
  rating: 4.3,
  isActive: true,
  openingHours: [],
  createdAt: ISODate,
  updatedAt: ISODate
}
```

For a chain, production systems commonly separate the brand from its physical branches. Each branch can then have its own location, opening hours, menu availability, and order queue.

The displayed `rating` is derived data. It can be cached here for fast listing, while reviews remain the source records from which it can be rebuilt.

### 3.4 Menu categories

`menuCategories` controls how a restaurant's menu is grouped and displayed.

```javascript
{
  _id: ObjectId,
  restaurantId: ObjectId,
  name: "Biryani",
  displayOrder: 1,
  isActive: true
}
```

### 3.5 Menu items

`menuItems` stores the current sellable version of a dish.

```javascript
{
  _id: ObjectId,
  restaurantId: ObjectId,
  categoryId: ObjectId,
  name: "Chicken Biryani",
  description: "Spicy chicken biryani",
  price: 25000, // paise; equals INR 250.00
  image: "food-image-url",
  isVeg: false,
  isAvailable: true,
  preparationTimeMinutes: 25,
  customizationGroups: [
    {
      name: "Size",
      minSelections: 1,
      maxSelections: 1,
      options: [
        { name: "Regular", additionalPrice: 0 },
        { name: "Large", additionalPrice: 10000 }
      ]
    }
  ],
  updatedAt: ISODate
}
```

Money should use integer minor units such as paise (or an exact decimal type), never binary floating point. Customizations are embedded because they are normally loaded with the item. If customization data becomes large or heavily reused, it can be normalized into separate collections.

### 3.6 Cart

`carts` represents a mutable, temporary selection.

```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  restaurantId: ObjectId,
  items: [
    {
      menuItemId: ObjectId,
      quantity: 2,
      selectedOptions: ["Large"],
      displayedUnitPrice: 35000
    }
  ],
  updatedAt: ISODate
}
```

The cart includes `restaurantId` because a typical food-delivery cart contains items from only one restaurant. Adding an item from another restaurant should prompt the customer to clear the old cart.

Cart prices are only estimates. At checkout, the server must load current menu prices, validate availability and customization choices, recalculate every amount, and ask the customer to accept material changes.

### 3.7 Orders

`orders` is the durable record of a checkout.

```javascript
{
  _id: ObjectId,
  orderNumber: "ORD10001",
  idempotencyKey: "user-123-checkout-456",
  userId: ObjectId,
  restaurantId: ObjectId,

  deliveryAddress: {
    addressLine: "Street 1",
    city: "Hyderabad",
    pincode: "500001",
    location: {
      type: "Point",
      coordinates: [78.4867, 17.3850]
    }
  },

  items: [
    {
      menuItemId: ObjectId,
      name: "Chicken Biryani",
      quantity: 2,
      unitPrice: 25000,
      selectedOptions: [],
      totalPrice: 50000
    }
  ],

  pricing: {
    currency: "INR",
    subtotal: 50000,
    tax: 2500,
    deliveryFee: 3000,
    discount: 5000,
    total: 50500
  },

  status: "PLACED",
  paymentStatus: "PENDING",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

There are two important snapshot decisions here:

- The delivery address is copied into the order. Editing a saved address later must not rewrite order history.
- The item name, selected options, and charged price are copied into the order. A later menu or price change must not alter an old receipt.

Embedding order items makes reading a normal-sized order simple and atomic. A separate `orderItems` collection/table is preferable when using a relational design, when orders can be unusually large, or when item-level analytics are a dominant query pattern.

`idempotencyKey` prevents two orders from being created when a client retries a timed-out checkout or the customer taps **Place order** twice. It should be unique within the appropriate customer or checkout scope.

### 3.8 Payments

`payments` records payment attempts independently of an order.

```javascript
{
  _id: ObjectId,
  orderId: ObjectId,
  userId: ObjectId,
  amount: 50500,
  currency: "INR",
  method: "UPI",
  gateway: "Razorpay",
  gatewayTransactionId: "TXN12345",
  status: "SUCCESS",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

An order may have multiple payment attempts because a payment can time out or fail and then be retried. The gateway transaction ID must be unique so repeated webhooks do not apply the same result twice. Refunds can be separate records or a dedicated `refunds` collection linked to the successful payment.

### 3.9 Delivery partners

`deliveryPartners` stores relatively stable rider information.

```javascript
{
  _id: ObjectId,
  name: "Delivery Partner",
  phone: "+919876543210",
  vehicleNumber: "TS00AB1234",
  status: "AVAILABLE",
  isActive: true,
  createdAt: ISODate,
  updatedAt: ISODate
}
```

The latest rapidly changing rider coordinates should usually live in a location-optimized store such as Redis Geo instead of rewriting the main partner document every few seconds.

### 3.10 Deliveries

`deliveries` connects an order to its assigned partner and tracks fulfillment timestamps.

```javascript
{
  _id: ObjectId,
  orderId: ObjectId,
  deliveryPartnerId: ObjectId,
  status: "ASSIGNED",
  pickupLocation: {
    type: "Point",
    coordinates: [78.4983, 17.4399]
  },
  dropLocation: {
    type: "Point",
    coordinates: [78.4867, 17.3850]
  },
  estimatedDeliveryTime: ISODate,
  assignedAt: ISODate,
  pickedUpAt: null,
  deliveredAt: null
}
```

An order normally has one active delivery, but the history may contain multiple assignment attempts when riders reject or abandon a job. Assignment must be an atomic conditional update so two partners cannot successfully accept the same delivery.

### 3.11 Reviews

`reviews` links feedback to a delivered order.

```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  restaurantId: ObjectId,
  orderId: ObjectId,
  rating: 5,
  comment: "Good food",
  createdAt: ISODate,
  updatedAt: ISODate
}
```

The service should verify that the order belongs to the user and was delivered. A unique `orderId` constraint allows at most one restaurant review per order in this simplified model.

### 3.12 Coupons

`coupons` defines offer rules.

```javascript
{
  _id: ObjectId,
  code: "SAVE50",
  discountType: "FLAT",
  discountValue: 5000,
  minimumOrderAmount: 20000,
  maximumDiscount: 5000,
  validFrom: ISODate,
  validUntil: ISODate,
  usageLimit: 1000,
  isActive: true
}
```

Real coupon rules often also need per-user limits, eligible restaurants, payment-method rules, and a `couponUsages` record. The applied code, rule version, and actual discount should be snapshotted in the order because coupon rules may change later.

### 3.13 Order events

`orderEvents` provides an append-only audit trail.

```javascript
{
  _id: ObjectId,
  orderId: ObjectId,
  previousStatus: "PLACED",
  newStatus: "CONFIRMED",
  changedBy: {
    actorType: "RESTAURANT",
    actorId: ObjectId
  },
  reason: null,
  timestamp: ISODate
}
```

The current status remains on `orders` for quick reads, while events explain how and when the order reached that status. This is useful for customer support, debugging, analytics, and audits.

## 4. Order lifecycle

The happy path is:

```text
PLACED
  -> CONFIRMED
  -> PREPARING
  -> READY_FOR_PICKUP
  -> PICKED_UP
  -> DELIVERED
```

The system also needs terminal and exceptional states such as `CANCELLED` and `DELIVERY_FAILED`. State transitions should be validated; for example, a delivered order cannot go back to preparing. Cancellation rules may depend on the current state and who initiated the cancellation.

Payment and delivery statuses should remain separate from order status:

- Payment can be `PENDING`, `AUTHORIZED`, `PAID`, `FAILED`, `PARTIALLY_REFUNDED`, or `REFUNDED`.
- Delivery can be `UNASSIGNED`, `ASSIGNED`, `AT_RESTAURANT`, `PICKED_UP`, `DELIVERED`, or `FAILED`.

Separating these state machines avoids forcing unrelated facts into one ambiguous status field.

## 5. Recommended indexes and constraints

Indexes should follow actual query patterns, but a reasonable starting set is:

| Collection | Index or constraint | Query/invariant supported |
|---|---|---|
| `users` | `{ email: 1 }`, unique | Sign-in and duplicate prevention |
| `users` | `{ phone: 1 }`, unique | Phone lookup and duplicate prevention |
| `addresses` | `{ userId: 1 }` | List a user's addresses |
| `restaurants` | `{ location: "2dsphere" }` | Nearby restaurant search |
| `menuCategories` | `{ restaurantId: 1, displayOrder: 1 }` | Ordered menu sections |
| `menuItems` | `{ restaurantId: 1, categoryId: 1, isAvailable: 1 }` | Load available menu items |
| `carts` | `{ userId: 1 }`, unique | One active cart per user |
| `orders` | `{ orderNumber: 1 }`, unique | Public order lookup |
| `orders` | `{ userId: 1, createdAt: -1 }` | Customer order history |
| `orders` | `{ restaurantId: 1, status: 1, createdAt: 1 }` | Restaurant work queue |
| `orders` | `{ userId: 1, idempotencyKey: 1 }`, unique | Duplicate checkout prevention |
| `payments` | `{ orderId: 1, createdAt: -1 }` | Payment attempts for an order |
| `payments` | `{ gatewayTransactionId: 1 }`, unique | Idempotent gateway callbacks |
| `deliveries` | `{ deliveryPartnerId: 1, status: 1 }` | Partner's active jobs |
| `reviews` | `{ orderId: 1 }`, unique | One review per eligible order |
| `reviews` | `{ restaurantId: 1, createdAt: -1 }` | Restaurant review feed |
| `orderEvents` | `{ orderId: 1, timestamp: 1 }` | Ordered status history |
| `coupons` | `{ code: 1 }`, unique | Coupon lookup |

A geospatial index answers “which restaurants are near this customer?” Search by restaurant name, cuisine, dish, typo, and relevance is better served by a search engine once basic database search is insufficient.

## 6. Important consistency boundaries

### Placing an order

Checkout should behave as one logical operation:

1. Read and validate the cart.
2. Recheck restaurant serviceability and item availability.
3. Recalculate item prices, tax, fees, and discounts on the server.
4. Create the order snapshot using an idempotency key.
5. Start or attach a payment attempt.

In PostgreSQL, the order and its items can be created in one database transaction. With MongoDB, embedding items allows the core order snapshot to be written atomically as one document; cross-document effects require a transaction or an eventual-consistency workflow.

### Processing payment callbacks

Payment gateways may send the same callback more than once or deliver callbacks out of order. Processing must be idempotent, verify the gateway signature, deduplicate by transaction/event ID, and permit only valid state transitions.

### Assigning a delivery partner

Use a compare-and-set update, database lock, or equivalent atomic claim. The update succeeds only while the delivery is still unassigned. This guarantees that concurrent riders cannot both win the same job.

### Publishing side effects

After a committed order change, the system may need to notify the customer, restaurant, search index, or analytics pipeline. An outbox pattern can persist the domain change and event in the same transaction, then publish the event asynchronously without losing it.

## 7. Storage choices

A pragmatic design does not need to put every workload in one database.

| Workload | Possible technology | Why |
|---|---|---|
| Users, restaurants, menus | PostgreSQL | Constraints and relational queries |
| Orders and payments | PostgreSQL | Transactions and financial consistency |
| Menu/read cache | Redis | Low-latency, high-volume reads |
| Live rider locations | Redis Geo | Frequent location updates and nearby queries |
| Restaurant and dish discovery | Elasticsearch/OpenSearch | Full-text and geospatial search |
| Domain-event transport | Kafka | Asynchronous processing and fan-out |

This is an evolution path, not a requirement for the first version. A well-indexed PostgreSQL database plus Redis can serve a substantial system. Extra stores should be introduced only when a measured access pattern justifies their operational cost.

## 8. MongoDB versus PostgreSQL

The shared model is shown as MongoDB documents, but the most important choice is the consistency and query model:

- MongoDB is convenient for aggregate-shaped reads, such as an order with its item snapshot in one document.
- PostgreSQL is a strong default for orders, payments, constraints, joins, and transactional workflows.
- In PostgreSQL, `order_items`, `payment_attempts`, and `order_events` would normally be child tables with foreign keys.
- In either database, immutable historical snapshots are still necessary. Normalization alone must not cause old orders to display current menu data.

For an interview, begin with one primary database, explain the access patterns and consistency boundaries, and add Redis, search, or event infrastructure only for a specific reason.

## 9. Core interview takeaways

1. An order is a historical snapshot, not a live view of the menu or saved address.
2. Payment attempts are separate from orders because retries and asynchronous callbacks are normal.
3. Order, payment, and delivery each have their own state machine.
4. Idempotency protects checkout and payment handling from duplicate requests.
5. Atomic conditional updates protect scarce assignments such as one delivery job.
6. Geospatial indexes support nearby discovery; a search engine supports richer text relevance.
7. `orderEvents` explains state history while the current status remains quick to read.
8. Indexes should be justified by concrete read paths, not added speculatively.
9. Caches and specialized stores are derived helpers; durable order/payment records remain the source of truth.
10. Start simple and split storage by workload only when scale or access patterns demand it.


## 10. Important interview questions
After understanding this data model, prepare for these questions:
1. Why do we separate Orders and Order Items?
2. Why do we store food item prices inside orders?
3. Why should payment be a separate collection?
4. How do you prevent duplicate orders when the customer clicks Place Order twice?
5. How do you handle payment failure?
6. How do you find nearby restaurants?
7. How do you find nearby delivery partners?
8. How do you prevent two delivery partners from accepting the same order?
9. How do you track order status in real time?
10. How do you handle restaurant menu price changes?
11. How would you scale the Orders collection?
12. How would you handle millions of orders per day?