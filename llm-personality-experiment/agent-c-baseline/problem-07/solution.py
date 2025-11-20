"""
Event-Driven Microservices E-Commerce Platform
Implements Order, Inventory, Payment, Notification, and Shipping services
Uses event sourcing and saga pattern for distributed transactions
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable
from enum import Enum
from datetime import datetime
import json
from collections import defaultdict, deque


class EventType(Enum):
    """Event types in the system"""
    ORDER_CREATED = "order_created"
    INVENTORY_RESERVED = "inventory_reserved"
    INVENTORY_RESERVE_FAILED = "inventory_reserve_failed"
    PAYMENT_PROCESSED = "payment_processed"
    PAYMENT_FAILED = "payment_failed"
    ORDER_CONFIRMED = "order_confirmed"
    ORDER_CANCELLED = "order_cancelled"
    SHIPPING_SCHEDULED = "shipping_scheduled"
    NOTIFICATION_SENT = "notification_sent"


@dataclass
class Event:
    """Base event class"""
    event_type: EventType
    aggregate_id: str
    timestamp: datetime
    data: Dict
    correlation_id: str  # Track saga flow


class EventBus:
    """Simple in-memory event bus for microservices communication"""

    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = defaultdict(list)
        self.event_store: List[Event] = []

    def subscribe(self, event_type: EventType, handler: Callable):
        """Subscribe to an event type"""
        self.subscribers[event_type].append(handler)

    def publish(self, event: Event):
        """Publish event to all subscribers"""
        self.event_store.append(event)
        print(f"[EventBus] Published: {event.event_type.value} - {event.aggregate_id}")

        # Notify subscribers
        for handler in self.subscribers[event.event_type]:
            try:
                handler(event)
            except Exception as e:
                print(f"[EventBus] Handler error: {e}")

    def get_events(self, aggregate_id: str) -> List[Event]:
        """Get all events for an aggregate (event sourcing)"""
        return [e for e in self.event_store if e.aggregate_id == aggregate_id]


class OrderService:
    """Order service - orchestrates the order saga"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.orders: Dict[str, Dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.INVENTORY_RESERVED, self.on_inventory_reserved)
        event_bus.subscribe(EventType.INVENTORY_RESERVE_FAILED, self.on_inventory_failed)
        event_bus.subscribe(EventType.PAYMENT_PROCESSED, self.on_payment_processed)
        event_bus.subscribe(EventType.PAYMENT_FAILED, self.on_payment_failed)

    def create_order(self, order_id: str, user_id: str, items: List[Dict], total: float):
        """Create new order and start saga"""
        self.orders[order_id] = {
            "order_id": order_id,
            "user_id": user_id,
            "items": items,
            "total": total,
            "status": "created"
        }

        # Publish order created event
        event = Event(
            event_type=EventType.ORDER_CREATED,
            aggregate_id=order_id,
            timestamp=datetime.now(),
            data={"user_id": user_id, "items": items, "total": total},
            correlation_id=order_id
        )
        self.event_bus.publish(event)

    def on_inventory_reserved(self, event: Event):
        """Handle inventory reservation success"""
        order_id = event.correlation_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "inventory_reserved"
            print(f"[OrderService] Order {order_id}: Inventory reserved")

    def on_inventory_failed(self, event: Event):
        """Handle inventory reservation failure - cancel order"""
        order_id = event.correlation_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "cancelled"
            cancel_event = Event(
                event_type=EventType.ORDER_CANCELLED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"reason": "insufficient_inventory"},
                correlation_id=order_id
            )
            self.event_bus.publish(cancel_event)

    def on_payment_processed(self, event: Event):
        """Handle payment success - confirm order"""
        order_id = event.correlation_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "confirmed"
            confirm_event = Event(
                event_type=EventType.ORDER_CONFIRMED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data=self.orders[order_id],
                correlation_id=order_id
            )
            self.event_bus.publish(confirm_event)

    def on_payment_failed(self, event: Event):
        """Handle payment failure - rollback and cancel"""
        order_id = event.correlation_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "cancelled"
            cancel_event = Event(
                event_type=EventType.ORDER_CANCELLED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"reason": "payment_failed"},
                correlation_id=order_id
            )
            self.event_bus.publish(cancel_event)


class InventoryService:
    """Inventory service - manages product inventory"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.inventory: Dict[str, int] = defaultdict(int)
        self.reservations: Dict[str, List[Dict]] = {}

        event_bus.subscribe(EventType.ORDER_CREATED, self.on_order_created)
        event_bus.subscribe(EventType.ORDER_CANCELLED, self.on_order_cancelled)

    def add_stock(self, product_id: str, quantity: int):
        """Add stock for a product"""
        self.inventory[product_id] += quantity

    def on_order_created(self, event: Event):
        """Try to reserve inventory for order"""
        order_id = event.correlation_id
        items = event.data["items"]

        # Check if all items available
        can_reserve = all(
            self.inventory.get(item["product_id"], 0) >= item["quantity"]
            for item in items
        )

        if can_reserve:
            # Reserve inventory
            for item in items:
                self.inventory[item["product_id"]] -= item["quantity"]

            self.reservations[order_id] = items

            # Publish success event
            reserve_event = Event(
                event_type=EventType.INVENTORY_RESERVED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"items": items},
                correlation_id=order_id
            )
            self.event_bus.publish(reserve_event)
        else:
            # Publish failure event
            fail_event = Event(
                event_type=EventType.INVENTORY_RESERVE_FAILED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"reason": "insufficient_stock"},
                correlation_id=order_id
            )
            self.event_bus.publish(fail_event)

    def on_order_cancelled(self, event: Event):
        """Release reserved inventory"""
        order_id = event.correlation_id
        if order_id in self.reservations:
            for item in self.reservations[order_id]:
                self.inventory[item["product_id"]] += item["quantity"]
            del self.reservations[order_id]
            print(f"[InventoryService] Released inventory for order {order_id}")


class PaymentService:
    """Payment service - processes payments"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.payments: Dict[str, Dict] = {}

        event_bus.subscribe(EventType.INVENTORY_RESERVED, self.on_inventory_reserved)

    def on_inventory_reserved(self, event: Event):
        """Process payment after inventory is reserved"""
        order_id = event.correlation_id

        # Simulate payment processing
        # In real system, would call payment gateway
        success = True  # Simulate successful payment

        if success:
            self.payments[order_id] = {
                "order_id": order_id,
                "status": "processed",
                "timestamp": datetime.now()
            }

            payment_event = Event(
                event_type=EventType.PAYMENT_PROCESSED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"payment_id": f"pay_{order_id}"},
                correlation_id=order_id
            )
            self.event_bus.publish(payment_event)
        else:
            fail_event = Event(
                event_type=EventType.PAYMENT_FAILED,
                aggregate_id=order_id,
                timestamp=datetime.now(),
                data={"reason": "card_declined"},
                correlation_id=order_id
            )
            self.event_bus.publish(fail_event)


class ShippingService:
    """Shipping service - schedules deliveries"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.shipments: Dict[str, Dict] = {}

        event_bus.subscribe(EventType.ORDER_CONFIRMED, self.on_order_confirmed)

    def on_order_confirmed(self, event: Event):
        """Schedule shipping for confirmed order"""
        order_id = event.correlation_id

        self.shipments[order_id] = {
            "order_id": order_id,
            "status": "scheduled",
            "estimated_delivery": "3-5 business days"
        }

        shipping_event = Event(
            event_type=EventType.SHIPPING_SCHEDULED,
            aggregate_id=order_id,
            timestamp=datetime.now(),
            data=self.shipments[order_id],
            correlation_id=order_id
        )
        self.event_bus.publish(shipping_event)


class NotificationService:
    """Notification service - sends notifications to users"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.notifications: List[Dict] = []

        # Subscribe to all relevant events
        event_bus.subscribe(EventType.ORDER_CONFIRMED, self.on_order_confirmed)
        event_bus.subscribe(EventType.ORDER_CANCELLED, self.on_order_cancelled)
        event_bus.subscribe(EventType.SHIPPING_SCHEDULED, self.on_shipping_scheduled)

    def on_order_confirmed(self, event: Event):
        """Notify user of order confirmation"""
        self._send_notification(event.correlation_id, "Order Confirmed", event.data)

    def on_order_cancelled(self, event: Event):
        """Notify user of order cancellation"""
        self._send_notification(event.correlation_id, "Order Cancelled", event.data)

    def on_shipping_scheduled(self, event: Event):
        """Notify user of shipping"""
        self._send_notification(event.correlation_id, "Order Shipped", event.data)

    def _send_notification(self, order_id: str, subject: str, data: Dict):
        """Send notification (simulated)"""
        notification = {
            "order_id": order_id,
            "subject": subject,
            "data": data,
            "timestamp": datetime.now()
        }
        self.notifications.append(notification)
        print(f"[NotificationService] Sent: {subject} for order {order_id}")


def test_ecommerce_platform():
    """Test the e-commerce platform"""
    print("=== E-Commerce Platform Test ===\n")

    # Initialize event bus and services
    event_bus = EventBus()
    order_service = OrderService(event_bus)
    inventory_service = InventoryService(event_bus)
    payment_service = PaymentService(event_bus)
    shipping_service = ShippingService(event_bus)
    notification_service = NotificationService(event_bus)

    print("Test 1: Successful order flow")
    print("-" * 50)

    # Add inventory
    inventory_service.add_stock("product_1", 100)
    inventory_service.add_stock("product_2", 50)

    # Create order
    order_service.create_order(
        order_id="order_123",
        user_id="user_456",
        items=[
            {"product_id": "product_1", "quantity": 2},
            {"product_id": "product_2", "quantity": 1}
        ],
        total=99.99
    )

    # Check final state
    assert order_service.orders["order_123"]["status"] == "confirmed"
    assert inventory_service.inventory["product_1"] == 98
    assert inventory_service.inventory["product_2"] == 49
    assert "order_123" in payment_service.payments
    assert "order_123" in shipping_service.shipments
    assert len(notification_service.notifications) >= 2
    print("\n✓ Test 1 PASSED\n")

    print("Test 2: Order cancellation due to insufficient inventory")
    print("-" * 50)

    # Try to order more than available
    order_service.create_order(
        order_id="order_124",
        user_id="user_456",
        items=[
            {"product_id": "product_1", "quantity": 200}  # Not enough stock
        ],
        total=199.99
    )

    # Check order was cancelled
    assert order_service.orders["order_124"]["status"] == "cancelled"
    print("\n✓ Test 2 PASSED\n")

    print("Test 3: Event sourcing - replay events")
    print("-" * 50)
    events = event_bus.get_events("order_123")
    print(f"Found {len(events)} events for order_123:")
    for event in events:
        print(f"  - {event.event_type.value}")
    assert len(events) >= 4  # Created, reserved, payment, confirmed
    print("\n✓ Test 3 PASSED\n")

    print("All tests passed!")


if __name__ == "__main__":
    test_ecommerce_platform()
