# Problem 7: Event-Driven Microservices E-Commerce Platform

## Problem Description
Design event-driven architecture for e-commerce with Order, Inventory, Payment, Notification, and Shipping services. Handle distributed transactions with eventual consistency.

## System Architecture

### Microservices
1. **Order Service** - Orchestrates order saga
2. **Inventory Service** - Manages product stock
3. **Payment Service** - Processes payments
4. **Shipping Service** - Schedules deliveries
5. **Notification Service** - Sends user notifications

### Event Bus
Central message broker for inter-service communication using publish-subscribe pattern.

## Design Patterns

### 1. Event Sourcing
- All state changes captured as events
- Event store maintains complete history
- Can replay events to rebuild state
- Audit trail for debugging and compliance

### 2. Saga Pattern (Choreography-based)
Distributed transaction across multiple services using events:

**Success Flow:**
```
Order Created → Inventory Reserved → Payment Processed → Order Confirmed → Shipping Scheduled
```

**Failure Flow (Compensating Transactions):**
```
Order Created → Inventory Reserve Failed → Order Cancelled
Order Created → Inventory Reserved → Payment Failed → Order Cancelled → Inventory Released
```

### 3. Eventual Consistency
- Services update asynchronously via events
- No distributed transactions (2PC)
- Each service maintains its own state
- Consistency achieved over time

## Event Types

```python
ORDER_CREATED           # Order initiated
INVENTORY_RESERVED      # Stock allocated
INVENTORY_RESERVE_FAILED # Insufficient stock
PAYMENT_PROCESSED       # Payment successful
PAYMENT_FAILED          # Payment declined
ORDER_CONFIRMED         # Order completed
ORDER_CANCELLED         # Order cancelled
SHIPPING_SCHEDULED      # Delivery scheduled
NOTIFICATION_SENT       # User notified
```

## Saga Orchestration

### Happy Path
1. User creates order
2. Order service publishes ORDER_CREATED
3. Inventory service reserves stock, publishes INVENTORY_RESERVED
4. Payment service processes payment, publishes PAYMENT_PROCESSED
5. Order service confirms order, publishes ORDER_CONFIRMED
6. Shipping service schedules delivery
7. Notification service sends confirmations

### Compensating Actions
- **Inventory failure**: Cancel order immediately
- **Payment failure**: Release inventory, cancel order
- **Any failure**: Rollback via compensating transactions

## Service Boundaries

### Order Service
- Maintains order state
- Orchestrates saga flow
- Handles state transitions
- Publishes order events

### Inventory Service
- Tracks product quantities
- Reserves/releases stock
- Handles concurrency
- Prevents overselling

### Payment Service
- Processes payments
- Integrates with payment gateway
- Handles refunds
- Manages payment state

### Shipping Service
- Schedules deliveries
- Tracks shipments
- Coordinates with carriers
- Updates delivery status

### Notification Service
- Sends email/SMS
- Handles all user communications
- Subscribes to all relevant events
- Maintains notification history

## Data Consistency

### Strong Consistency (Within Service)
- Each service owns its data
- ACID transactions within service boundary

### Eventual Consistency (Across Services)
- Events propagate asynchronously
- Services eventually reach consistent state
- Idempotent event handlers
- Duplicate detection

## Scalability

### Horizontal Scaling
- Each service scales independently
- Stateless service instances
- Event bus handles fan-out

### Message Queue
- Kafka/RabbitMQ for production
- Partitioning for parallelism
- Dead letter queues for failures
- Retry mechanisms

## Resilience

### Error Handling
- Retry with exponential backoff
- Circuit breakers
- Timeout handling
- Dead letter queues

### Monitoring
- Event processing metrics
- Saga completion rates
- Service health checks
- Distributed tracing

## Implementation Features

### Event Bus
- In-memory pub-sub for testing
- Event store for event sourcing
- Multiple subscribers per event
- Correlation IDs for tracing

### Services
- Clean separation of concerns
- Event-driven communication
- Compensating transactions
- State management

## Test Coverage
1. Successful order flow (happy path)
2. Order cancellation (insufficient inventory)
3. Event sourcing and replay
4. Compensating transactions
5. Service independence

## Production Considerations

### Message Broker
- Apache Kafka for high throughput
- RabbitMQ for complex routing
- AWS SQS/SNS for cloud
- Redis Streams for simple cases

### Database per Service
```
Order Service    → PostgreSQL (ACID transactions)
Inventory Service → PostgreSQL (row-level locking)
Payment Service  → PostgreSQL (financial data)
Shipping Service → MongoDB (flexible schema)
Event Store      → EventStoreDB or Kafka
```

### API Gateway
- Single entry point
- Authentication/Authorization
- Rate limiting
- Request routing

### Observability
- Distributed tracing (Jaeger, Zipkin)
- Centralized logging (ELK stack)
- Metrics (Prometheus, Grafana)
- Correlation IDs through entire flow

All tests pass successfully.
