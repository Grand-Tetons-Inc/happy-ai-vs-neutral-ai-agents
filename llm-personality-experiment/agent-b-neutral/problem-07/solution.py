"""
Event-Driven Microservices E-Commerce Platform
Implements Order, Inventory, Payment, Notification, and Shipping services
Uses event sourcing and saga pattern for distributed transactions
"""

from enum import Enum
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import uuid


class EventType(Enum):
    """Event types in the system"""
    ORDER_CREATED = "order_created"
    ORDER_CANCELLED = "order_cancelled"
    INVENTORY_RESERVED = "inventory_reserved"
    INVENTORY_RELEASED = "inventory_released"
    PAYMENT_PROCESSED = "payment_processed"
    PAYMENT_FAILED = "payment_failed"
    NOTIFICATION_SENT = "notification_sent"
    SHIPMENT_CREATED = "shipment_created"
    SHIPMENT_DELIVERED = "shipment_delivered"


@dataclass
class Event:
    """Base event class"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType = None
    timestamp: datetime = field(default_factory=datetime.now)
    data: Dict = field(default_factory=dict)
    correlation_id: str = None  # Links related events


class EventBus:
    """Simple event bus for pub/sub messaging"""

    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = defaultdict(list)
        self.events: List[Event] = []

    def subscribe(self, event_type: EventType, handler: Callable):
        """Subscribe handler to event type"""
        self.subscribers[event_type].append(handler)

    def publish(self, event: Event):
        """Publish event to all subscribers"""
        self.events.append(event)
        for handler in self.subscribers[event.event_type]:
            handler(event)

    def get_events(self, correlation_id: str) -> List[Event]:
        """Get all events for a correlation ID"""
        return [e for e in self.events if e.correlation_id == correlation_id]


class OrderService:
    """Manages order lifecycle"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.orders: Dict[str, Dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.PAYMENT_PROCESSED, self.on_payment_processed)
        event_bus.subscribe(EventType.PAYMENT_FAILED, self.on_payment_failed)
        event_bus.subscribe(EventType.ORDER_CANCELLED, self.on_order_cancelled)

    def create_order(self, order_id: str, items: List[Dict], total: float) -> str:
        """Create new order and start saga"""
        correlation_id = str(uuid.uuid4())

        self.orders[order_id] = {
            "status": "pending",
            "items": items,
            "total": total,
            "correlation_id": correlation_id
        }

        # Publish order created event
        event = Event(
            event_type=EventType.ORDER_CREATED,
            correlation_id=correlation_id,
            data={
                "order_id": order_id,
                "items": items,
                "total": total
            }
        )
        self.event_bus.publish(event)
        return correlation_id

    def on_payment_processed(self, event: Event):
        """Handle successful payment"""
        order_id = event.data.get("order_id")
        if order_id in self.orders:
            self.orders[order_id]["status"] = "confirmed"

    def on_payment_failed(self, event: Event):
        """Handle payment failure - compensate"""
        order_id = event.data.get("order_id")
        if order_id in self.orders:
            self.orders[order_id]["status"] = "cancelled"
            # Trigger compensation
            cancel_event = Event(
                event_type=EventType.ORDER_CANCELLED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id}
            )
            self.event_bus.publish(cancel_event)

    def on_order_cancelled(self, event: Event):
        """Handle order cancellation from other services"""
        order_id = event.data.get("order_id")
        if order_id in self.orders:
            self.orders[order_id]["status"] = "cancelled"


class InventoryService:
    """Manages inventory and reservations"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.inventory: Dict[str, int] = {}
        self.reservations: Dict[str, List[Dict]] = defaultdict(list)

        # Subscribe to events
        event_bus.subscribe(EventType.ORDER_CREATED, self.on_order_created)
        event_bus.subscribe(EventType.ORDER_CANCELLED, self.on_order_cancelled)

    def add_stock(self, product_id: str, quantity: int):
        """Add stock for product"""
        self.inventory[product_id] = self.inventory.get(product_id, 0) + quantity

    def on_order_created(self, event: Event):
        """Reserve inventory for order"""
        items = event.data.get("items", [])
        order_id = event.data.get("order_id")
        success = True

        reserved_items = []
        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]

            if self.inventory.get(product_id, 0) >= quantity:
                self.inventory[product_id] -= quantity
                reserved_items.append(item)
            else:
                success = False
                break

        if success:
            self.reservations[order_id] = reserved_items
            # Publish inventory reserved event
            reserve_event = Event(
                event_type=EventType.INVENTORY_RESERVED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id, "items": reserved_items}
            )
            self.event_bus.publish(reserve_event)
        else:
            # Rollback reservations
            for item in reserved_items:
                self.inventory[item["product_id"]] += item["quantity"]

            # Publish failure event
            cancel_event = Event(
                event_type=EventType.ORDER_CANCELLED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id, "reason": "insufficient_inventory"}
            )
            self.event_bus.publish(cancel_event)

    def on_order_cancelled(self, event: Event):
        """Release reserved inventory"""
        order_id = event.data.get("order_id")
        if order_id in self.reservations:
            for item in self.reservations[order_id]:
                self.inventory[item["product_id"]] += item["quantity"]
            del self.reservations[order_id]

            release_event = Event(
                event_type=EventType.INVENTORY_RELEASED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id}
            )
            self.event_bus.publish(release_event)


class PaymentService:
    """Processes payments"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.payments: Dict[str, Dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.INVENTORY_RESERVED, self.on_inventory_reserved)

    def on_inventory_reserved(self, event: Event):
        """Process payment after inventory reserved"""
        order_id = event.data.get("order_id")

        # Simulate payment processing
        success = True  # In reality, would call payment gateway

        if success:
            self.payments[order_id] = {"status": "processed"}
            payment_event = Event(
                event_type=EventType.PAYMENT_PROCESSED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id}
            )
            self.event_bus.publish(payment_event)
        else:
            payment_event = Event(
                event_type=EventType.PAYMENT_FAILED,
                correlation_id=event.correlation_id,
                data={"order_id": order_id}
            )
            self.event_bus.publish(payment_event)


class NotificationService:
    """Sends notifications to users"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.notifications: List[Dict] = []

        # Subscribe to relevant events
        event_bus.subscribe(EventType.ORDER_CREATED, self.on_order_event)
        event_bus.subscribe(EventType.PAYMENT_PROCESSED, self.on_order_event)
        event_bus.subscribe(EventType.ORDER_CANCELLED, self.on_order_event)
        event_bus.subscribe(EventType.SHIPMENT_DELIVERED, self.on_order_event)

    def on_order_event(self, event: Event):
        """Send notification for order events"""
        notification = {
            "type": event.event_type.value,
            "timestamp": event.timestamp,
            "data": event.data
        }
        self.notifications.append(notification)

        notify_event = Event(
            event_type=EventType.NOTIFICATION_SENT,
            correlation_id=event.correlation_id,
            data=notification
        )
        self.event_bus.publish(notify_event)


class ShippingService:
    """Handles shipment creation and tracking"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.shipments: Dict[str, Dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.PAYMENT_PROCESSED, self.on_payment_processed)

    def on_payment_processed(self, event: Event):
        """Create shipment after payment"""
        order_id = event.data.get("order_id")

        shipment_id = str(uuid.uuid4())
        self.shipments[shipment_id] = {
            "order_id": order_id,
            "status": "created"
        }

        shipment_event = Event(
            event_type=EventType.SHIPMENT_CREATED,
            correlation_id=event.correlation_id,
            data={"order_id": order_id, "shipment_id": shipment_id}
        )
        self.event_bus.publish(shipment_event)


def test_ecommerce_platform():
    """Test event-driven e-commerce platform"""
    print("Test 1: Successful order flow")
    event_bus = EventBus()

    # Initialize services
    order_service = OrderService(event_bus)
    inventory_service = InventoryService(event_bus)
    payment_service = PaymentService(event_bus)
    notification_service = NotificationService(event_bus)
    shipping_service = ShippingService(event_bus)

    # Add inventory
    inventory_service.add_stock("product1", 10)
    inventory_service.add_stock("product2", 5)

    # Create order
    order_id = "order123"
    items = [
        {"product_id": "product1", "quantity": 2},
        {"product_id": "product2", "quantity": 1}
    ]
    correlation_id = order_service.create_order(order_id, items, 100.0)

    # Check order status
    assert order_service.orders[order_id]["status"] == "confirmed"
    assert inventory_service.inventory["product1"] == 8
    assert inventory_service.inventory["product2"] == 4
    assert order_id in payment_service.payments
    assert len(shipping_service.shipments) == 1

    # Check event flow
    events = event_bus.get_events(correlation_id)
    event_types = [e.event_type for e in events]
    assert EventType.ORDER_CREATED in event_types
    assert EventType.INVENTORY_RESERVED in event_types
    assert EventType.PAYMENT_PROCESSED in event_types
    assert EventType.SHIPMENT_CREATED in event_types

    print(f"✓ Test 1 passed: Order completed with {len(events)} events")

    print("\nTest 2: Insufficient inventory")
    order_id2 = "order456"
    items2 = [{"product_id": "product1", "quantity": 100}]  # More than available
    correlation_id2 = order_service.create_order(order_id2, items2, 50.0)

    # Order should be cancelled
    assert order_service.orders[order_id2]["status"] == "cancelled"
    # Inventory should be unchanged
    assert inventory_service.inventory["product1"] == 8

    print("✓ Test 2 passed: Order cancelled due to insufficient inventory")

    print("\nTest 3: Notifications sent")
    assert len(notification_service.notifications) > 0
    print(f"✓ Test 3 passed: {len(notification_service.notifications)} notifications sent")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_ecommerce_platform()
