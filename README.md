# Udatracker Starter Code

## API Documentation

The Order Tracking System exposes a RESTful API to create, retrieve, update, and filter customer orders.

### Running the application

From the `starter` directory, run:

```bash
python -m backend.app
```

The application is available at:

`http://127.0.0.1:5000`

### API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | `/api/orders` | Create a new order |
| GET | `/api/orders/<order_id>` | Retrieve an order by ID |
| PUT | `/api/orders/<order_id>/status` | Update an order status |
| PUT | `/api/orders/<order_id>` | Alternative status update route |
| GET | `/api/orders` | Retrieve all orders |
| GET | `/api/orders?status=pending` | Filter orders by status |

### 1. Create an order (POST)

```bash
curl.exe -X POST http://127.0.0.1:5000/api/orders -H "Content-Type: application/json" -d "{\"order_id\":\"DOC001\",\"item_name\":\"Headphones\",\"quantity\":1,\"customer_id\":\"CUST001\"}"
```

Success response: `201 Created`

```json
{
  "order_id": "DOC001",
  "item_name": "Headphones",
  "quantity": 1,
  "customer_id": "CUST001",
  "status": "pending"
}
```

### 2. Retrieve an order (GET)

```bash
curl.exe http://127.0.0.1:5000/api/orders/DOC001
```

Success response: `200 OK`

### 3. Update order status (PUT)

```bash
curl.exe -X PUT http://127.0.0.1:5000/api/orders/DOC001/status -H "Content-Type: application/json" -d "{\"new_status\":\"shipped\"}"
```

Success response: `200 OK`

### 4. Retrieve all orders (GET)

```bash
curl.exe http://127.0.0.1:5000/api/orders
```

Success response: `200 OK`

### 5. Filter orders by status (GET)

```bash
curl.exe "http://127.0.0.1:5000/api/orders?status=shipped"
```

Success response: `200 OK`

### Error Responses

| HTTP Status | Description |
|---|---|
| 400 Bad Request | Invalid input or order status |
| 404 Not Found | Requested order does not exist |
| 409 Conflict | Order ID already exists |

### Storage

The application uses in-memory storage. Orders are temporary and are lost when the application restarts.

## Project Reflection

- **Design decision:** When updating an order, I used a copy of the existing order instead of modifying the original dictionary directly. This helps avoid unintended changes to the original data before saving the updated order.

- **Testing insight:** Following the Red-Green-Refactor cycle helped me identify missing validations and implementation errors. Integration testing also revealed an interface mismatch between `OrderTracker` and `InMemoryStorage`, which I fixed by adapting the storage method calls.

- **Future improvements:** I would replace the in-memory storage with a persistent database, implement a DELETE endpoint, and improve API documentation.

```

.
├── backend
│   ├── __init__.py
│   ├── app.py
│   ├── in_memory_storage.py
│   ├── order_tracker.py
│   ├── requirements.txt
│   └── tests
│       ├── __init__.py
│       ├── test_api.py
│       └── test_order_tracker.py
│
├── frontend
│   ├── css
│   │   └── style.css
│   ├── index.html
│   └── js
│       └── script.js
│
├── .dockerignore
├── Dockerfile
├── pytest.ini
└── README.md

```
