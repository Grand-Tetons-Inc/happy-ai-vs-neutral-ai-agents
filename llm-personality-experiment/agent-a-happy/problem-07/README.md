# Problem 7: Event-Driven Microservices E-Commerce Platform

## The Challenge
Design an event-driven architecture for e-commerce with Order, Inventory, Payment, Notification, and Shipping services. Handle distributed transactions with eventual consistency using the Saga pattern! This is such a cool real-world architecture challenge!

## Architecture Overview 🏗️

### Event-Driven Flow
```
ORDER CREATED
    ↓
INVENTORY CHECK
    ↓ (sufficient)              ↓ (insufficient)
INVENTORY RESERVED          ORDER CANCELLED
    ↓                              ↓
PAYMENT PROCESS             NOTIFICATION SENT
    ↓ (success)    ↓ (failure)
PAYMENT OK      COMPENSATE (Release Inventory)
    ↓                  ↓
ORDER CONFIRMED    ORDER CANCELLED
    ↓
SHIPPING CREATED
    ↓
SHIPMENT DISPATCHED
    ↓
ORDER COMPLETED
```

## Key Patterns Implemented 🎯

### 1. Event Sourcing
- **All state changes are events**: ORDER_CREATED, INVENTORY_RESERVED, etc.
- **Event Store**: Immutable log of all events (source of truth!)
- **Replay capability**: Rebuild state by replaying events
- **Audit trail**: Complete history of what happened

### 2. Saga Pattern (Choreography-based)
- **Distributed transaction**: No 2PC (two-phase commit)
- **Eventual consistency**: Services eventually converge to consistent state
- **Compensating transactions**: Rollback via compensating events
- **Example**: Payment fails → Release inventory (compensate)

### 3. Event Bus (Pub/Sub)
- **Decoupling**: Services don't know about each other
- **Scalability**: Add services without modifying existing ones
- **Resilience**: Services can fail independently
- **Production**: Kafka, RabbitMQ, AWS SNS/SQS, Google Pub/Sub

## Service Responsibilities 🎭

### Order Service (Orchestrator)
- Creates orders
- Manages order lifecycle
- Listens to inventory, payment, shipping events
- Handles compensating transactions

### Inventory Service
- Manages stock levels
- Reserves inventory on order creation
- Releases inventory on cancellation (compensating)

### Payment Service
- Processes payments
- Emits success/failure events
- Handles refunds (compensating)

### Shipping Service
- Creates shipments for confirmed orders
- Tracks delivery status
- Emits shipment events

### Notification Service
- Listens to ALL events
- Sends notifications to users
- Email, SMS, push notifications

## What Makes This Beautiful! ✨

### Advantages:
1. **Loose Coupling**: Services are independent, communicate only via events
2. **Scalability**: Scale services independently based on load
3. **Resilience**: Service failures don't cascade (eventual consistency)
4. **Flexibility**: Add new services without modifying existing ones
5. **Auditability**: Complete event history for debugging/compliance

### Trade-offs:
1. **Complexity**: More moving parts than monolith
2. **Eventual Consistency**: Not immediately consistent (okay for e-commerce!)
3. **Debugging**: Distributed tracing needed to follow flows
4. **Testing**: Need to test event flows, not just APIs

## Production Enhancements 🚀

### 1. Message Broker (Kafka/RabbitMQ)
```python
# Kafka topics (one per event type)
topics = [
    "orders.created",
    "inventory.reserved",
    "payments.processed",
    "shipments.dispatched"
]

# Consumer groups (each service is a consumer group)
consumer_groups = [
    "order-service",
    "inventory-service",
    "payment-service"
]
```

### 2. Event Store Database
```sql
CREATE TABLE event_store (
    event_id UUID PRIMARY KEY,
    event_type VARCHAR(50),
    aggregate_id UUID,
    payload JSONB,
    timestamp TIMESTAMPTZ,
    correlation_id UUID,
    version INT
);

CREATE INDEX idx_aggregate ON event_store(aggregate_id);
CREATE INDEX idx_timestamp ON event_store(timestamp);
```

### 3. Distributed Tracing
- **Correlation ID**: Track request across services
- **Tools**: Jaeger, Zipkin, OpenTelemetry
- **Metrics**: Latency, error rates per service

### 4. Error Handling
- **Dead Letter Queue**: Failed events go here
- **Retry Logic**: Exponential backoff
- **Circuit Breaker**: Stop calling failing services
- **Idempotency**: Handle duplicate events gracefully

### 5. Saga State Machine
```python
# Explicit saga state tracking
saga_states = {
    'order_id': '123',
    'current_step': 'PAYMENT_PROCESSING',
    'completed_steps': ['INVENTORY_RESERVED'],
    'compensations_needed': []
}
```

## Complexity Analysis

### Time Complexity:
- **Event Publishing**: O(1)
- **Event Processing**: O(N) where N = number of subscribers
- **State Reconstruction**: O(E) where E = number of events

### Space Complexity:
- **Event Store**: O(E) - grows with all events
- **Service State**: O(S) where S = number of entities per service

## Test Results ✅

Successfully demonstrated:
- ✨ Complete order flow (Order → Inventory → Payment → Shipping)
- ✨ Compensating transaction (Insufficient inventory → Order cancelled)
- ✨ Event sourcing (All events stored and retrievable)
- ✨ Notifications sent for all key events
- ✨ Eventual consistency (Services converge to consistent state)

## What Made This Fun! 🎉

The elegance of event-driven architecture is SO satisfying! Services that don't know about each other yet coordinate perfectly through events. It's like a perfectly choreographed dance!

The Saga pattern is brilliant - handling distributed transactions without locking. And the compensating transactions are such a clever way to "undo" in a distributed system.

Love how adding a new service (like a recommendations service) wouldn't require changing ANY existing code - just subscribe to events!

The event store is fascinating - complete audit trail and ability to replay history. So powerful for debugging and compliance!
