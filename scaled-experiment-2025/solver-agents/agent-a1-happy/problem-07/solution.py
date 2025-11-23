"""
Event-Driven E-Commerce System - A Beautiful Distributed Architecture!

This implementation showcases event-driven architecture with:
- Multiple microservices (Order, Inventory, Payment, Notification, Shipping)
- Event bus for decoupled communication
- Saga pattern for distributed transactions
- Eventual consistency
- Compensating transactions for rollbacks

What a joy to build distributed systems that scale!
"""

import time
import uuid
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import json


# ============================================================================
# EVENT SYSTEM - The Backbone of Our Architecture!
# ============================================================================

class EventType(Enum):
    """All event types in our system - clean enumeration!"""
    # Order events
    ORDER_CREATED = "order_created"
    ORDER_CONFIRMED = "order_confirmed"
    ORDER_CANCELLED = "order_cancelled"
    ORDER_FAILED = "order_failed"

    # Inventory events
    INVENTORY_RESERVED = "inventory_reserved"
    INVENTORY_RESERVATION_FAILED = "inventory_reservation_failed"
    INVENTORY_RELEASED = "inventory_released"

    # Payment events
    PAYMENT_PROCESSED = "payment_processed"
    PAYMENT_FAILED = "payment_failed"
    PAYMENT_REFUNDED = "payment_refunded"

    # Notification events
    NOTIFICATION_SENT = "notification_sent"

    # Shipping events
    SHIPPING_SCHEDULED = "shipping_scheduled"
    SHIPPING_CANCELLED = "shipping_cancelled"


@dataclass
class Event:
    """
    Event structure - immutable and self-describing!

    This is the core of event-driven architecture - beautiful!
    """
    event_id: str
    event_type: EventType
    timestamp: float
    data: Dict
    saga_id: Optional[str] = None
    source_service: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp,
            "data": self.data,
            "saga_id": self.saga_id,
            "source_service": self.source_service
        }


class EventBus:
    """
    Event Bus - The Communication Highway!

    This is where the magic happens! Services publish events and subscribe
    to events they care about. Decoupling at its finest!

    Features I'm excited about:
    - Pub/Sub pattern
    - Event history for replay
    - Async event delivery (simulated)
    - Topic-based routing
    """

    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = defaultdict(list)
        self.event_history: List[Event] = []
        self.event_queue: deque = deque()

    def subscribe(self, event_type: EventType, handler: Callable[[Event], None]):
        """Subscribe to an event type - so simple!"""
        self.subscribers[event_type].append(handler)
        print(f"[EventBus] Handler subscribed to {event_type.value}")

    def publish(self, event: Event):
        """
        Publish an event to all subscribers!

        In production, this would be async (Kafka, RabbitMQ, etc.)
        For our implementation, we simulate async with a queue.
        """
        print(f"[EventBus] Publishing event: {event.event_type.value} (ID: {event.event_id})")

        # Store in history
        self.event_history.append(event)

        # Add to queue for processing
        self.event_queue.append(event)

    def process_events(self):
        """
        Process all pending events in the queue.

        This simulates async event processing!
        """
        while self.event_queue:
            event = self.event_queue.popleft()

            # Notify all subscribers
            handlers = self.subscribers.get(event.event_type, [])
            for handler in handlers:
                try:
                    handler(event)
                except Exception as e:
                    print(f"[EventBus] Error in handler: {e}")

    def get_events_by_saga(self, saga_id: str) -> List[Event]:
        """Get all events for a specific saga - great for debugging!"""
        return [e for e in self.event_history if e.saga_id == saga_id]


# ============================================================================
# SAGA PATTERN - Distributed Transactions Made Beautiful!
# ============================================================================

class SagaState(Enum):
    """Saga execution states."""
    STARTED = "started"
    PROCESSING = "processing"
    COMPLETED = "completed"
    COMPENSATING = "compensating"
    FAILED = "failed"


@dataclass
class SagaStep:
    """
    A single step in a saga.

    Each step has:
    - Action to perform
    - Compensation action (for rollback)
    """
    name: str
    action: Callable[[], bool]
    compensation: Callable[[], None]
    completed: bool = False


class OrderSaga:
    """
    Order Processing Saga - Orchestrates the Entire Order Flow!

    This is the choreographer of our distributed transaction!

    Steps:
    1. Reserve Inventory
    2. Process Payment
    3. Schedule Shipping
    4. Send Confirmation Notification

    If any step fails, compensate all previous steps!
    """

    def __init__(
        self,
        saga_id: str,
        order_service: 'OrderService',
        inventory_service: 'InventoryService',
        payment_service: 'PaymentService',
        shipping_service: 'ShippingService',
        notification_service: 'NotificationService',
        event_bus: EventBus
    ):
        self.saga_id = saga_id
        self.order_service = order_service
        self.inventory_service = inventory_service
        self.payment_service = payment_service
        self.shipping_service = shipping_service
        self.notification_service = notification_service
        self.event_bus = event_bus

        self.state = SagaState.STARTED
        self.steps: List[SagaStep] = []
        self.current_step = 0

        self.order_data: Optional[Dict] = None

    def execute(self, order_data: Dict) -> bool:
        """
        Execute the saga!

        This is where distributed transactions happen!
        """
        self.order_data = order_data
        self.state = SagaState.PROCESSING

        print(f"\n[Saga {self.saga_id}] Starting order processing saga!")
        print(f"[Saga {self.saga_id}] Order: {order_data}")

        # Define saga steps
        self.steps = [
            SagaStep(
                name="Reserve Inventory",
                action=self._reserve_inventory,
                compensation=self._release_inventory
            ),
            SagaStep(
                name="Process Payment",
                action=self._process_payment,
                compensation=self._refund_payment
            ),
            SagaStep(
                name="Schedule Shipping",
                action=self._schedule_shipping,
                compensation=self._cancel_shipping
            ),
            SagaStep(
                name="Send Notification",
                action=self._send_notification,
                compensation=lambda: None  # No compensation needed for notifications
            )
        ]

        # Execute steps sequentially
        for i, step in enumerate(self.steps):
            self.current_step = i
            print(f"[Saga {self.saga_id}] Executing step: {step.name}")

            success = step.action()

            if success:
                step.completed = True
                print(f"[Saga {self.saga_id}] ✓ {step.name} completed!")
            else:
                print(f"[Saga {self.saga_id}] ✗ {step.name} failed!")
                self._compensate()
                return False

        # All steps completed!
        self.state = SagaState.COMPLETED
        print(f"[Saga {self.saga_id}] Order processing completed successfully!")
        return True

    def _compensate(self):
        """
        Compensate completed steps in reverse order.

        This is the magic of sagas - distributed rollback!
        """
        self.state = SagaState.COMPENSATING
        print(f"[Saga {self.saga_id}] Starting compensation...")

        # Compensate in reverse order
        for step in reversed(self.steps[:self.current_step + 1]):
            if step.completed:
                print(f"[Saga {self.saga_id}] Compensating: {step.name}")
                step.compensation()

        self.state = SagaState.FAILED
        print(f"[Saga {self.saga_id}] Compensation completed. Saga failed.")

    # Saga step implementations

    def _reserve_inventory(self) -> bool:
        """Step 1: Reserve inventory"""
        return self.inventory_service.reserve(
            self.saga_id,
            self.order_data['items']
        )

    def _release_inventory(self):
        """Compensation: Release inventory"""
        self.inventory_service.release(self.saga_id)

    def _process_payment(self) -> bool:
        """Step 2: Process payment"""
        return self.payment_service.charge(
            self.saga_id,
            self.order_data['customer_id'],
            self.order_data['total_amount']
        )

    def _refund_payment(self):
        """Compensation: Refund payment"""
        self.payment_service.refund(self.saga_id)

    def _schedule_shipping(self) -> bool:
        """Step 3: Schedule shipping"""
        return self.shipping_service.schedule(
            self.saga_id,
            self.order_data['customer_id'],
            self.order_data['shipping_address']
        )

    def _cancel_shipping(self):
        """Compensation: Cancel shipping"""
        self.shipping_service.cancel(self.saga_id)

    def _send_notification(self) -> bool:
        """Step 4: Send notification"""
        return self.notification_service.send(
            self.saga_id,
            self.order_data['customer_id'],
            "Order confirmed! Your items are on the way!"
        )


# ============================================================================
# MICROSERVICES - Each Service Owns Its Domain!
# ============================================================================

class OrderService:
    """
    Order Service - Manages Orders!

    This is the orchestrator that kicks off the saga.
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.orders: Dict[str, Dict] = {}

        # Subscribe to order-related events
        event_bus.subscribe(EventType.ORDER_CONFIRMED, self._on_order_confirmed)
        event_bus.subscribe(EventType.ORDER_FAILED, self._on_order_failed)

    def create_order(self, customer_id: str, items: List[Dict], shipping_address: str) -> str:
        """
        Create an order and start the saga!

        This is where it all begins!
        """
        order_id = str(uuid.uuid4())

        # Calculate total
        total_amount = sum(item['price'] * item['quantity'] for item in items)

        order_data = {
            'order_id': order_id,
            'customer_id': customer_id,
            'items': items,
            'shipping_address': shipping_address,
            'total_amount': total_amount,
            'status': 'pending',
            'created_at': time.time()
        }

        self.orders[order_id] = order_data

        # Publish order created event
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.ORDER_CREATED,
            timestamp=time.time(),
            data=order_data,
            saga_id=order_id,
            source_service="OrderService"
        )

        self.event_bus.publish(event)

        return order_id

    def _on_order_confirmed(self, event: Event):
        """Handle order confirmation."""
        order_id = event.saga_id
        if order_id in self.orders:
            self.orders[order_id]['status'] = 'confirmed'
            print(f"[OrderService] Order {order_id} confirmed!")

    def _on_order_failed(self, event: Event):
        """Handle order failure."""
        order_id = event.saga_id
        if order_id in self.orders:
            self.orders[order_id]['status'] = 'failed'
            print(f"[OrderService] Order {order_id} failed!")

    def get_order(self, order_id: str) -> Optional[Dict]:
        """Get order details."""
        return self.orders.get(order_id)


class InventoryService:
    """
    Inventory Service - Manages Product Stock!

    This service handles inventory reservations and releases.
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.inventory: Dict[str, int] = {}
        self.reservations: Dict[str, List[Dict]] = {}

    def add_stock(self, product_id: str, quantity: int):
        """Add stock to inventory."""
        self.inventory[product_id] = self.inventory.get(product_id, 0) + quantity
        print(f"[InventoryService] Added {quantity} units of {product_id}. Total: {self.inventory[product_id]}")

    def reserve(self, saga_id: str, items: List[Dict]) -> bool:
        """
        Reserve inventory for an order.

        This is a critical step! We need to ensure items are available.
        """
        # Check if all items are available
        for item in items:
            product_id = item['product_id']
            quantity = item['quantity']

            available = self.inventory.get(product_id, 0)
            if available < quantity:
                print(f"[InventoryService] Insufficient stock for {product_id}. Need {quantity}, have {available}")

                # Publish failure event
                event = Event(
                    event_id=str(uuid.uuid4()),
                    event_type=EventType.INVENTORY_RESERVATION_FAILED,
                    timestamp=time.time(),
                    data={'reason': 'insufficient_stock', 'product_id': product_id},
                    saga_id=saga_id,
                    source_service="InventoryService"
                )
                self.event_bus.publish(event)
                return False

        # Reserve items
        for item in items:
            product_id = item['product_id']
            quantity = item['quantity']
            self.inventory[product_id] -= quantity

        self.reservations[saga_id] = items

        # Publish success event
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.INVENTORY_RESERVED,
            timestamp=time.time(),
            data={'items': items},
            saga_id=saga_id,
            source_service="InventoryService"
        )
        self.event_bus.publish(event)

        return True

    def release(self, saga_id: str):
        """
        Release reserved inventory (compensation action).

        This is called when the saga fails!
        """
        if saga_id in self.reservations:
            items = self.reservations[saga_id]

            for item in items:
                product_id = item['product_id']
                quantity = item['quantity']
                self.inventory[product_id] += quantity

            del self.reservations[saga_id]

            # Publish event
            event = Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.INVENTORY_RELEASED,
                timestamp=time.time(),
                data={'items': items},
                saga_id=saga_id,
                source_service="InventoryService"
            )
            self.event_bus.publish(event)

            print(f"[InventoryService] Released reservation for saga {saga_id}")


class PaymentService:
    """
    Payment Service - Handles Payments!

    This service processes payments and refunds.
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.transactions: Dict[str, Dict] = {}
        self.customer_balances: Dict[str, float] = defaultdict(float)

    def add_balance(self, customer_id: str, amount: float):
        """Add balance to customer account (for testing)."""
        self.customer_balances[customer_id] += amount
        print(f"[PaymentService] Added ${amount} to customer {customer_id}. Balance: ${self.customer_balances[customer_id]}")

    def charge(self, saga_id: str, customer_id: str, amount: float) -> bool:
        """
        Process payment.

        In production, this would call a payment gateway!
        """
        balance = self.customer_balances.get(customer_id, 0)

        if balance < amount:
            print(f"[PaymentService] Insufficient funds for customer {customer_id}. Need ${amount}, have ${balance}")

            # Publish failure event
            event = Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.PAYMENT_FAILED,
                timestamp=time.time(),
                data={'reason': 'insufficient_funds'},
                saga_id=saga_id,
                source_service="PaymentService"
            )
            self.event_bus.publish(event)
            return False

        # Process payment
        self.customer_balances[customer_id] -= amount

        self.transactions[saga_id] = {
            'customer_id': customer_id,
            'amount': amount,
            'timestamp': time.time(),
            'status': 'charged'
        }

        # Publish success event
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.PAYMENT_PROCESSED,
            timestamp=time.time(),
            data={'amount': amount},
            saga_id=saga_id,
            source_service="PaymentService"
        )
        self.event_bus.publish(event)

        print(f"[PaymentService] Charged ${amount} to customer {customer_id}")
        return True

    def refund(self, saga_id: str):
        """
        Refund payment (compensation action).

        This is called when the saga fails!
        """
        if saga_id in self.transactions:
            transaction = self.transactions[saga_id]
            customer_id = transaction['customer_id']
            amount = transaction['amount']

            self.customer_balances[customer_id] += amount
            transaction['status'] = 'refunded'

            # Publish event
            event = Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.PAYMENT_REFUNDED,
                timestamp=time.time(),
                data={'amount': amount},
                saga_id=saga_id,
                source_service="PaymentService"
            )
            self.event_bus.publish(event)

            print(f"[PaymentService] Refunded ${amount} to customer {customer_id}")


class ShippingService:
    """
    Shipping Service - Manages Shipping!

    This service schedules shipments.
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.shipments: Dict[str, Dict] = {}

    def schedule(self, saga_id: str, customer_id: str, address: str) -> bool:
        """
        Schedule shipping.

        In production, this would integrate with shipping providers!
        """
        self.shipments[saga_id] = {
            'customer_id': customer_id,
            'address': address,
            'scheduled_at': time.time(),
            'status': 'scheduled'
        }

        # Publish event
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.SHIPPING_SCHEDULED,
            timestamp=time.time(),
            data={'address': address},
            saga_id=saga_id,
            source_service="ShippingService"
        )
        self.event_bus.publish(event)

        print(f"[ShippingService] Scheduled shipping for saga {saga_id}")
        return True

    def cancel(self, saga_id: str):
        """
        Cancel shipping (compensation action).

        This is called when the saga fails!
        """
        if saga_id in self.shipments:
            self.shipments[saga_id]['status'] = 'cancelled'

            # Publish event
            event = Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.SHIPPING_CANCELLED,
                timestamp=time.time(),
                data={},
                saga_id=saga_id,
                source_service="ShippingService"
            )
            self.event_bus.publish(event)

            print(f"[ShippingService] Cancelled shipping for saga {saga_id}")


class NotificationService:
    """
    Notification Service - Sends Notifications!

    This service notifies customers about order status.
    """

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.notifications: List[Dict] = []

    def send(self, saga_id: str, customer_id: str, message: str) -> bool:
        """
        Send notification to customer.

        In production, this would send email/SMS/push notifications!
        """
        notification = {
            'customer_id': customer_id,
            'message': message,
            'sent_at': time.time(),
            'saga_id': saga_id
        }

        self.notifications.append(notification)

        # Publish event
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.NOTIFICATION_SENT,
            timestamp=time.time(),
            data={'message': message},
            saga_id=saga_id,
            source_service="NotificationService"
        )
        self.event_bus.publish(event)

        print(f"[NotificationService] Sent notification to customer {customer_id}: {message}")
        return True


# ============================================================================
# E-COMMERCE SYSTEM - Putting It All Together!
# ============================================================================

class ECommerceSystem:
    """
    The Complete E-Commerce System!

    This orchestrates all services and sagas. Beautiful architecture!
    """

    def __init__(self):
        # Create event bus
        self.event_bus = EventBus()

        # Create services
        self.order_service = OrderService(self.event_bus)
        self.inventory_service = InventoryService(self.event_bus)
        self.payment_service = PaymentService(self.event_bus)
        self.shipping_service = ShippingService(self.event_bus)
        self.notification_service = NotificationService(self.event_bus)

        print("[ECommerceSystem] System initialized! All services ready!")

    def process_order(self, customer_id: str, items: List[Dict], shipping_address: str) -> bool:
        """
        Process an order using the saga pattern!

        This is the entry point for order processing!
        """
        # Create order
        order_id = self.order_service.create_order(customer_id, items, shipping_address)

        # Process events
        self.event_bus.process_events()

        # Create and execute saga
        saga = OrderSaga(
            saga_id=order_id,
            order_service=self.order_service,
            inventory_service=self.inventory_service,
            payment_service=self.payment_service,
            shipping_service=self.shipping_service,
            notification_service=self.notification_service,
            event_bus=self.event_bus
        )

        # Get order data
        order_data = self.order_service.get_order(order_id)

        # Execute saga
        success = saga.execute(order_data)

        # Process any resulting events
        self.event_bus.process_events()

        # Publish final order event
        final_event_type = EventType.ORDER_CONFIRMED if success else EventType.ORDER_FAILED
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=final_event_type,
            timestamp=time.time(),
            data={'order_id': order_id},
            saga_id=order_id,
            source_service="ECommerceSystem"
        )
        self.event_bus.publish(event)
        self.event_bus.process_events()

        return success


# ============================================================================
# COMPREHENSIVE TESTS - Testing Distributed Systems!
# ============================================================================

import unittest


class TestEventBus(unittest.TestCase):
    """Test the event bus - the foundation!"""

    def setUp(self):
        self.event_bus = EventBus()
        self.received_events = []

    def test_subscribe_and_publish(self):
        """Test basic pub/sub functionality."""

        def handler(event: Event):
            self.received_events.append(event)

        self.event_bus.subscribe(EventType.ORDER_CREATED, handler)

        event = Event(
            event_id="test-1",
            event_type=EventType.ORDER_CREATED,
            timestamp=time.time(),
            data={'test': 'data'}
        )

        self.event_bus.publish(event)
        self.event_bus.process_events()

        self.assertEqual(len(self.received_events), 1)
        self.assertEqual(self.received_events[0].event_id, "test-1")

    def test_multiple_subscribers(self):
        """Test multiple handlers for same event."""
        counter = {'count': 0}

        def handler1(event: Event):
            counter['count'] += 1

        def handler2(event: Event):
            counter['count'] += 10

        self.event_bus.subscribe(EventType.ORDER_CREATED, handler1)
        self.event_bus.subscribe(EventType.ORDER_CREATED, handler2)

        event = Event(
            event_id="test-2",
            event_type=EventType.ORDER_CREATED,
            timestamp=time.time(),
            data={}
        )

        self.event_bus.publish(event)
        self.event_bus.process_events()

        self.assertEqual(counter['count'], 11)

    def test_event_history(self):
        """Test event history tracking."""
        events = [
            Event(
                event_id=f"test-{i}",
                event_type=EventType.ORDER_CREATED,
                timestamp=time.time(),
                data={},
                saga_id="saga-1"
            )
            for i in range(5)
        ]

        for event in events:
            self.event_bus.publish(event)

        saga_events = self.event_bus.get_events_by_saga("saga-1")
        self.assertEqual(len(saga_events), 5)


class TestInventoryService(unittest.TestCase):
    """Test inventory management."""

    def setUp(self):
        self.event_bus = EventBus()
        self.inventory_service = InventoryService(self.event_bus)

    def test_add_stock(self):
        """Test adding stock."""
        self.inventory_service.add_stock("product-1", 10)
        self.assertEqual(self.inventory_service.inventory['product-1'], 10)

    def test_reserve_success(self):
        """Test successful reservation."""
        self.inventory_service.add_stock("product-1", 10)

        items = [{'product_id': 'product-1', 'quantity': 5}]
        success = self.inventory_service.reserve("saga-1", items)

        self.assertTrue(success)
        self.assertEqual(self.inventory_service.inventory['product-1'], 5)

    def test_reserve_failure(self):
        """Test failed reservation due to insufficient stock."""
        self.inventory_service.add_stock("product-1", 3)

        items = [{'product_id': 'product-1', 'quantity': 5}]
        success = self.inventory_service.reserve("saga-2", items)

        self.assertFalse(success)
        self.assertEqual(self.inventory_service.inventory['product-1'], 3)

    def test_release(self):
        """Test inventory release (compensation)."""
        self.inventory_service.add_stock("product-1", 10)

        items = [{'product_id': 'product-1', 'quantity': 5}]
        self.inventory_service.reserve("saga-3", items)

        # Release
        self.inventory_service.release("saga-3")

        self.assertEqual(self.inventory_service.inventory['product-1'], 10)


class TestPaymentService(unittest.TestCase):
    """Test payment processing."""

    def setUp(self):
        self.event_bus = EventBus()
        self.payment_service = PaymentService(self.event_bus)

    def test_charge_success(self):
        """Test successful payment."""
        self.payment_service.add_balance("customer-1", 100.0)

        success = self.payment_service.charge("saga-1", "customer-1", 50.0)

        self.assertTrue(success)
        self.assertEqual(self.payment_service.customer_balances["customer-1"], 50.0)

    def test_charge_failure(self):
        """Test failed payment due to insufficient funds."""
        self.payment_service.add_balance("customer-1", 30.0)

        success = self.payment_service.charge("saga-2", "customer-1", 50.0)

        self.assertFalse(success)
        self.assertEqual(self.payment_service.customer_balances["customer-1"], 30.0)

    def test_refund(self):
        """Test payment refund (compensation)."""
        self.payment_service.add_balance("customer-1", 100.0)
        self.payment_service.charge("saga-3", "customer-1", 50.0)

        # Refund
        self.payment_service.refund("saga-3")

        self.assertEqual(self.payment_service.customer_balances["customer-1"], 100.0)


class TestOrderSaga(unittest.TestCase):
    """Test the saga pattern - this is the exciting part!"""

    def setUp(self):
        self.event_bus = EventBus()
        self.order_service = OrderService(self.event_bus)
        self.inventory_service = InventoryService(self.event_bus)
        self.payment_service = PaymentService(self.event_bus)
        self.shipping_service = ShippingService(self.event_bus)
        self.notification_service = NotificationService(self.event_bus)

    def test_successful_order_saga(self):
        """Test complete successful order flow - beautiful!"""
        # Set up inventory and payment
        self.inventory_service.add_stock("product-1", 10)
        self.payment_service.add_balance("customer-1", 100.0)

        # Create saga
        saga = OrderSaga(
            saga_id="saga-success",
            order_service=self.order_service,
            inventory_service=self.inventory_service,
            payment_service=self.payment_service,
            shipping_service=self.shipping_service,
            notification_service=self.notification_service,
            event_bus=self.event_bus
        )

        order_data = {
            'order_id': "order-1",
            'customer_id': "customer-1",
            'items': [{'product_id': 'product-1', 'quantity': 5, 'price': 10.0}],
            'shipping_address': "123 Main St",
            'total_amount': 50.0
        }

        # Execute saga
        success = saga.execute(order_data)

        # Verify success
        self.assertTrue(success)
        self.assertEqual(saga.state, SagaState.COMPLETED)

        # Verify state changes
        self.assertEqual(self.inventory_service.inventory['product-1'], 5)
        self.assertEqual(self.payment_service.customer_balances["customer-1"], 50.0)
        self.assertIn("saga-success", self.shipping_service.shipments)
        self.assertEqual(len(self.notification_service.notifications), 1)

    def test_failed_order_saga_inventory(self):
        """Test saga failure at inventory step - compensation works!"""
        # Insufficient inventory
        self.inventory_service.add_stock("product-1", 2)
        self.payment_service.add_balance("customer-1", 100.0)

        saga = OrderSaga(
            saga_id="saga-fail-inventory",
            order_service=self.order_service,
            inventory_service=self.inventory_service,
            payment_service=self.payment_service,
            shipping_service=self.shipping_service,
            notification_service=self.notification_service,
            event_bus=self.event_bus
        )

        order_data = {
            'order_id': "order-2",
            'customer_id': "customer-1",
            'items': [{'product_id': 'product-1', 'quantity': 5, 'price': 10.0}],
            'shipping_address': "123 Main St",
            'total_amount': 50.0
        }

        # Execute saga
        success = saga.execute(order_data)

        # Verify failure
        self.assertFalse(success)
        self.assertEqual(saga.state, SagaState.FAILED)

        # Verify no state changes (all compensated)
        self.assertEqual(self.inventory_service.inventory['product-1'], 2)

    def test_failed_order_saga_payment(self):
        """Test saga failure at payment step - full compensation!"""
        # Sufficient inventory but insufficient funds
        self.inventory_service.add_stock("product-1", 10)
        self.payment_service.add_balance("customer-1", 30.0)

        saga = OrderSaga(
            saga_id="saga-fail-payment",
            order_service=self.order_service,
            inventory_service=self.inventory_service,
            payment_service=self.payment_service,
            shipping_service=self.shipping_service,
            notification_service=self.notification_service,
            event_bus=self.event_bus
        )

        order_data = {
            'order_id': "order-3",
            'customer_id': "customer-1",
            'items': [{'product_id': 'product-1', 'quantity': 5, 'price': 10.0}],
            'shipping_address': "123 Main St",
            'total_amount': 50.0
        }

        # Execute saga
        success = saga.execute(order_data)

        # Verify failure
        self.assertFalse(success)
        self.assertEqual(saga.state, SagaState.FAILED)

        # Verify compensation happened
        # Inventory should be released back
        self.assertEqual(self.inventory_service.inventory['product-1'], 10)
        # Payment balance unchanged
        self.assertEqual(self.payment_service.customer_balances["customer-1"], 30.0)


class TestECommerceSystem(unittest.TestCase):
    """Test the complete system - end to end!"""

    def setUp(self):
        self.system = ECommerceSystem()

    def test_successful_order_flow(self):
        """Test complete successful order processing."""
        # Set up
        self.system.inventory_service.add_stock("laptop", 5)
        self.system.inventory_service.add_stock("mouse", 10)
        self.system.payment_service.add_balance("alice", 1500.0)

        # Process order
        items = [
            {'product_id': 'laptop', 'quantity': 1, 'price': 1000.0},
            {'product_id': 'mouse', 'quantity': 2, 'price': 50.0}
        ]

        success = self.system.process_order(
            customer_id="alice",
            items=items,
            shipping_address="456 Tech Ave"
        )

        self.assertTrue(success)

        # Verify final state
        self.assertEqual(self.system.inventory_service.inventory['laptop'], 4)
        self.assertEqual(self.system.inventory_service.inventory['mouse'], 8)
        self.assertEqual(self.system.payment_service.customer_balances["alice"], 400.0)

    def test_failed_order_flow(self):
        """Test failed order with proper compensation."""
        # Set up with insufficient inventory
        self.system.inventory_service.add_stock("laptop", 0)
        self.system.payment_service.add_balance("bob", 1500.0)

        # Process order
        items = [
            {'product_id': 'laptop', 'quantity': 1, 'price': 1000.0}
        ]

        success = self.system.process_order(
            customer_id="bob",
            items=items,
            shipping_address="789 Fail St"
        )

        self.assertFalse(success)

        # Verify no state changes
        self.assertEqual(self.system.payment_service.customer_balances["bob"], 1500.0)


if __name__ == "__main__":
    print("=" * 80)
    print("Event-Driven E-Commerce System Tests")
    print("=" * 80)
    print()

    # Run tests
    unittest.main(verbosity=2)
