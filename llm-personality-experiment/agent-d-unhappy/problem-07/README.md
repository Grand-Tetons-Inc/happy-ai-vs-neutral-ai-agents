# Problem 7: Event-Driven Microservices E-Commerce Platform

## System Overview
Design event-driven architecture for e-commerce with Order, Inventory, Payment, Notification, and Shipping services handling distributed transactions with eventual consistency.

## Architecture Patterns

### 1. Event Sourcing
- Store all state changes as sequence of events
- Event store is source of truth
- Can rebuild state by replaying events
- Complete audit trail
- Time travel debugging possible

### 2. Saga Pattern (Choreography)
- Distributed transaction management
- Each service publishes events after local transaction
- Other services listen and react
- Compensating transactions for rollback
- No central coordinator (vs orchestration)

### 3. CQRS (Command Query Responsibility Segregation)
- Separate read and write models
- Optimized read views
- Event handlers update read models
- Eventual consistency

## Service Boundaries

### Order Service
**Responsibilities:**
- Create and manage orders
- Coordinate order lifecycle
- Track order state transitions

**Events Published:**
- ORDER_CREATED
- ORDER_CONFIRMED
- ORDER_FAILED
- ORDER_CANCELLED

**Events Subscribed:**
- INVENTORY_RESERVED / INVENTORY_INSUFFICIENT
- PAYMENT_COMPLETED / PAYMENT_FAILED

### Inventory Service
**Responsibilities:**
- Manage product stock levels
- Reserve/release inventory
- Handle stock updates

**Events Published:**
- INVENTORY_RESERVED
- INVENTORY_INSUFFICIENT
- INVENTORY_RELEASED

**Events Subscribed:**
- ORDER_CREATED
- ORDER_CANCELLED (release)

### Payment Service
**Responsibilities:**
- Process payments
- Handle refunds
- Payment gateway integration

**Events Published:**
- PAYMENT_COMPLETED
- PAYMENT_FAILED
- PAYMENT_REFUNDED

**Events Subscribed:**
- INVENTORY_RESERVED (trigger payment)
- ORDER_CANCELLED (refund)

### Shipping Service
**Responsibilities:**
- Schedule shipments
- Track delivery
- Carrier integration

**Events Published:**
- SHIPPING_SCHEDULED
- SHIPPING_DISPATCHED
- SHIPPING_DELIVERED

**Events Subscribed:**
- ORDER_CONFIRMED

### Notification Service
**Responsibilities:**
- Send customer notifications
- Email, SMS, push notifications
- Template management

**Events Published:**
- NOTIFICATION_SENT

**Events Subscribed:**
- All major events (ORDER_CONFIRMED, SHIPPING_SCHEDULED, etc.)

## Saga Flow - Happy Path

1. **Customer creates order** → ORDER_CREATED event
2. **Inventory Service** reserves stock → INVENTORY_RESERVED event
3. **Payment Service** processes payment → PAYMENT_COMPLETED event
4. **Order Service** confirms order → ORDER_CONFIRMED event
5. **Shipping Service** schedules shipment → SHIPPING_SCHEDULED event
6. **Notification Service** sends confirmations → NOTIFICATION_SENT events

## Saga Flow - Failure Scenarios

### Insufficient Inventory
1. ORDER_CREATED
2. INVENTORY_INSUFFICIENT (compensation starts)
3. ORDER_FAILED
4. Notification sent

### Payment Failure
1. ORDER_CREATED
2. INVENTORY_RESERVED
3. PAYMENT_FAILED (compensation starts)
4. INVENTORY_RELEASED (compensating transaction)
5. ORDER_FAILED
6. Notification sent

### Shipping Failure
1. ORDER_CREATED → INVENTORY_RESERVED → PAYMENT_COMPLETED → ORDER_CONFIRMED
2. SHIPPING_FAILED (compensation starts)
3. PAYMENT_REFUNDED
4. INVENTORY_RELEASED
5. ORDER_CANCELLED
6. Notification sent

## Event Bus Implementation

### Technology Options
1. **Kafka**: High throughput, durable, partitioned
2. **RabbitMQ**: Flexible routing, AMQP protocol
3. **AWS SNS/SQS**: Managed service, AWS ecosystem
4. **NATS**: Lightweight, high performance
5. **Redis Streams**: Simple, fast, good for moderate scale

### Event Bus Features
- Publish/Subscribe pattern
- Guaranteed delivery (at-least-once)
- Event ordering (per partition/key)
- Dead letter queue for failed events
- Event replay capability

## Data Consistency

### Eventual Consistency
- Services have local databases
- Updates propagate via events
- Temporary inconsistencies acceptable
- Eventually converge to consistent state

### Compensating Transactions
- Undo operations when saga fails
- Example: Release inventory, refund payment
- Idempotency crucial (events may be replayed)
- Track saga state to prevent duplicate compensation

## Handling Edge Cases

### Duplicate Events (Idempotency)
- Each event has unique ID
- Track processed event IDs
- Ignore duplicate events
- Use database transactions with event processing

### Ordering Issues
- Events may arrive out of order
- Use event versioning/sequence numbers
- State machine to validate transitions
- Buffer events if prerequisites not met

### Service Failures
- Event queue persists events
- Retry with exponential backoff
- Circuit breaker to prevent cascade
- Dead letter queue for permanent failures

## Monitoring & Observability

### Metrics
- Event processing latency
- Saga success/failure rates
- Service health
- Queue depths
- Error rates per event type

### Distributed Tracing
- Correlation ID across services
- Track saga progress
- Identify bottlenecks
- Debug failures

### Event Store Queries
- Audit trail
- Reconstruct state at any point
- Analytics on event patterns
- Compliance reporting

## Implementation Notes

The provided solution demonstrates:
- Event-driven architecture with pub/sub
- Saga pattern with choreography
- Event sourcing (event store)
- Compensating transactions
- Service boundaries and responsibilities
- Happy path and failure scenarios

For production deployment:
- Use proper message broker (Kafka, RabbitMQ)
- Implement persistent event store
- Add distributed tracing
- Implement proper idempotency
- Add circuit breakers
- Set up monitoring and alerting
- Implement event versioning
- Add dead letter queues
- Implement saga orchestration for complex flows
- Use database transactions with outbox pattern

## Trade-offs

**Pros:**
- Services are decoupled
- Easy to add new services
- Scalable independently
- Complete audit trail
- Resilient to partial failures

**Cons:**
- Eventual consistency complexity
- Debugging distributed flows is hard
- No ACID guarantees across services
- Compensating transactions are complex
- More infrastructure to manage
- Testing is more complex

## Testing Strategy
- Unit tests for each service
- Integration tests for saga flows
- Chaos engineering for failure scenarios
- Event replay tests
- Idempotency tests
- Performance tests under load
