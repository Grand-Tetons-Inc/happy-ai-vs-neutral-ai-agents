# Problem 7: Event-Driven Microservices E-Commerce Platform

## Problem Description
Design event-driven architecture for e-commerce with Order, Inventory, Payment, Notification, and Shipping services. Handle distributed transactions with eventual consistency.

## Architecture

### Services
1. **Order Service**: Manages order lifecycle
2. **Inventory Service**: Handles stock and reservations
3. **Payment Service**: Processes payments
4. **Notification Service**: Sends user notifications
5. **Shipping Service**: Creates and tracks shipments

### Event Bus
- Pub/sub messaging pattern
- Asynchronous communication between services
- Event sourcing for audit trail

## Event Flow (Saga Pattern)

### Successful Order:
1. Order Created → 2. Inventory Reserved → 3. Payment Processed → 4. Shipment Created → 5. Notifications Sent

### Compensating Transactions:
- Insufficient inventory → Cancel order
- Payment failed → Release inventory, cancel order

## Implementation Details

### Event Types
- ORDER_CREATED, ORDER_CANCELLED
- INVENTORY_RESERVED, INVENTORY_RELEASED
- PAYMENT_PROCESSED, PAYMENT_FAILED
- NOTIFICATION_SENT
- SHIPMENT_CREATED, SHIPMENT_DELIVERED

### Saga Coordination
- Orchestration via event bus
- Correlation ID links related events
- Compensating actions for failures

### Eventual Consistency
- Services operate independently
- State eventually consistent across services
- Event log provides audit trail

## Key Patterns

### Event Sourcing
- All state changes captured as events
- Complete event history maintained
- Enables replay and debugging

### Saga Pattern
- Distributed transaction coordination
- Choreography-based (no central orchestrator)
- Compensating transactions for rollback

### Pub/Sub Messaging
- Loose coupling between services
- Multiple subscribers per event type
- Asynchronous processing

## Scalability
- Services scale independently
- Event bus can be distributed (Kafka, RabbitMQ)
- Stateless services enable horizontal scaling

## Resilience
- Service failures don't block other services
- Compensating transactions handle failures
- Event replay enables recovery
