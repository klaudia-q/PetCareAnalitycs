# Entity Relationship Diagram

Raw layer — 7 tables loaded from CSV into DuckDB.

```mermaid
erDiagram
    users {
        int id PK
        string first_name
        string last_name
        string email
        string pesel
        date date_of_birth
        string address
        string phone_number
        timestamp created_at
    }

    staff {
        int id PK
        string first_name
        string last_name
        string email
        string role
        int salary
        date hire_date
        timestamp created_at
    }

    services {
        int id PK
        string name
        string category
        float price
        int duration
    }

    orders {
        int order_id PK
        int user_id FK
        timestamp order_date
        float total_price
        string status
    }

    order_items {
        int id PK
        int order_id FK
        int service_id FK
        float price_at_transaction
    }

    payments {
        int id PK
        int order_id FK
        float amount
        timestamp payment_date
        string payment_method
        string status
        string transaction_id
    }

    appointments {
        int id PK
        int service_id FK
        int staff_id FK
        date date
        string time
        boolean available
        timestamp created_at
        timestamp updated_at
    }

    users ||--o{ orders : "places"
    orders ||--o{ order_items : "contains"
    services ||--o{ order_items : "included in"
    orders ||--o{ payments : "paid by"
    services ||--o{ appointments : "scheduled as"
    staff ||--o{ appointments : "assigned to"
```

## Notes

- `payments` contains ~2% intentional duplicate `transaction_id` values (data quality test scenario)
- `orders.total_price` has ~5% intentional discrepancies vs sum of `order_items.price_at_transaction`
- `staff` is not linked to `orders` — staff assignment happens at appointment level only
