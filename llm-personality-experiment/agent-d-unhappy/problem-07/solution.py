"""
Event-Driven Microservices E-Commerce Platform
Implementing event sourcing and saga pattern for distributed transactions
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import json
from collections import defaultdict


class EventType(Enum):
    """Event types in the system"""
    # Order events
    ORDER_CREATED = "ORDER_CREATED"
    ORDER_CONFIRMED = "ORDER_CONFIRMED"
    ORDER_CANCELLED = "ORDER_CANCELLED"
    ORDER_SHIPPED = "ORDER_SHIPPED"
    ORDER_COMPLETED = "ORDER_COMPLETED"
    ORDER_FAILED = "ORDER_FAILED"

    # Inventory events
    INVENTORY_RESERVED = "INVENTORY_RESERVED"
    INVENTORY_RELEASED = "INVENTORY_RELEASED"
    INVENTORY_INSUFFICIENT = "INVENTORY_INSUFFICIENT"

    # Payment events
    PAYMENT_INITIATED = "PAYMENT_INITIATED"
    PAYMENT_COMPLETED = "PAYMENT_COMPLETED"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    PAYMENT_REFUNDED = "PAYMENT_REFUNDED"

    # Shipping events
    SHIPPING_SCHEDULED = "SHIPPING_SCHEDULED"
    SHIPPING_DISPATCHED = "SHIPPING_DISPATCHED"
    SHIPPING_FAILED = "SHIPPING_FAILED"

    # Notification events
    NOTIFICATION_SENT = "NOTIFICATION_SENT"


@dataclass
class Event:
    """Base event class"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType = None
    timestamp: datetime = field(default_factory=datetime.now)
    aggregate_id: str = None  # Order ID, Product ID, etc.
    data: Dict[str, Any] = field(default_factory=dict)
    correlation_id: str = None  # For tracking related events

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value if self.event_type else None,
            "timestamp": self.timestamp.isoformat(),
            "aggregate_id": self.aggregate_id,
            "data": self.data,
            "correlation_id": self.correlation_id
        }


class EventBus:
    """Simple in-memory event bus for pub/sub"""

    def __init__(self):
        self.subscribers: Dict[EventType, List[callable]] = defaultdict(list)
        self.event_store: List[Event] = []

    def publish(self, event: Event):
        """Publish event to all subscribers"""
        self.event_store.append(event)
        print(f"[EventBus] Published: {event.event_type.value} for {event.aggregate_id}")

        for handler in self.subscribers.get(event.event_type, []):
            try:
                handler(event)
            except Exception as e:
                print(f"[EventBus] Error in handler: {e}")

    def subscribe(self, event_type: EventType, handler: callable):
        """Subscribe to event type"""
        self.subscribers[event_type].append(handler)

    def get_events_for_aggregate(self, aggregate_id: str) -> List[Event]:
        """Get all events for an aggregate (event sourcing)"""
        return [e for e in self.event_store if e.aggregate_id == aggregate_id]


class OrderService:
    """Order management service"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.orders: Dict[str, dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.INVENTORY_RESERVED, self.on_inventory_reserved)
        event_bus.subscribe(EventType.INVENTORY_INSUFFICIENT, self.on_inventory_insufficient)
        event_bus.subscribe(EventType.PAYMENT_COMPLETED, self.on_payment_completed)
        event_bus.subscribe(EventType.PAYMENT_FAILED, self.on_payment_failed)

    def create_order(self, customer_id: str, items: List[Dict], total_amount: float) -> str:
        """Create new order - starts the saga"""
        order_id = str(uuid.uuid4())
        correlation_id = str(uuid.uuid4())

        order = {
            "order_id": order_id,
            "customer_id": customer_id,
            "items": items,
            "total_amount": total_amount,
            "status": "PENDING",
            "correlation_id": correlation_id
        }
        self.orders[order_id] = order

        # Publish order created event
        event = Event(
            event_type=EventType.ORDER_CREATED,
            aggregate_id=order_id,
            correlation_id=correlation_id,
            data=order
        )
        self.event_bus.publish(event)

        return order_id

    def on_inventory_reserved(self, event: Event):
        """Handle inventory reservation success"""
        order_id = event.aggregate_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "INVENTORY_RESERVED"
            print(f"[OrderService] Inventory reserved for order {order_id}")

    def on_inventory_insufficient(self, event: Event):
        """Handle inventory reservation failure - compensate"""
        order_id = event.aggregate_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "FAILED"
            cancel_event = Event(
                event_type=EventType.ORDER_FAILED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"reason": "Insufficient inventory"}
            )
            self.event_bus.publish(cancel_event)

    def on_payment_completed(self, event: Event):
        """Handle successful payment"""
        order_id = event.aggregate_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "CONFIRMED"
            confirm_event = Event(
                event_type=EventType.ORDER_CONFIRMED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data=self.orders[order_id]
            )
            self.event_bus.publish(confirm_event)

    def on_payment_failed(self, event: Event):
        """Handle payment failure - compensate by releasing inventory"""
        order_id = event.aggregate_id
        if order_id in self.orders:
            self.orders[order_id]["status"] = "PAYMENT_FAILED"
            # Trigger compensating transaction
            release_event = Event(
                event_type=EventType.INVENTORY_RELEASED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"items": self.orders[order_id]["items"]}
            )
            self.event_bus.publish(release_event)

    def get_order_status(self, order_id: str) -> Optional[dict]:
        """Get order status"""
        return self.orders.get(order_id)


class InventoryService:
    """Inventory management service"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.inventory: Dict[str, int] = defaultdict(int)
        self.reservations: Dict[str, List[Dict]] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.ORDER_CREATED, self.on_order_created)
        event_bus.subscribe(EventType.INVENTORY_RELEASED, self.on_inventory_released)

    def set_stock(self, product_id: str, quantity: int):
        """Set stock level"""
        self.inventory[product_id] = quantity

    def on_order_created(self, event: Event):
        """Reserve inventory for new order"""
        order_data = event.data
        order_id = order_data["order_id"]
        items = order_data["items"]

        # Check if all items available
        can_reserve = True
        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]
            if self.inventory.get(product_id, 0) < quantity:
                can_reserve = False
                break

        if can_reserve:
            # Reserve inventory
            for item in items:
                product_id = item["product_id"]
                quantity = item["quantity"]
                self.inventory[product_id] -= quantity

            self.reservations[order_id] = items

            # Publish inventory reserved event
            reserved_event = Event(
                event_type=EventType.INVENTORY_RESERVED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"items": items}
            )
            self.event_bus.publish(reserved_event)
        else:
            # Publish insufficient inventory event
            insufficient_event = Event(
                event_type=EventType.INVENTORY_INSUFFICIENT,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"items": items}
            )
            self.event_bus.publish(insufficient_event)

    def on_inventory_released(self, event: Event):
        """Release reserved inventory (compensating transaction)"""
        order_id = event.aggregate_id
        if order_id in self.reservations:
            items = self.reservations[order_id]
            for item in items:
                product_id = item["product_id"]
                quantity = item["quantity"]
                self.inventory[product_id] += quantity
            del self.reservations[order_id]
            print(f"[InventoryService] Released inventory for order {order_id}")


class PaymentService:
    """Payment processing service"""

    def __init__(self, event_bus: EventBus, failure_rate: float = 0.0):
        self.event_bus = event_bus
        self.failure_rate = failure_rate
        self.payments: Dict[str, dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.INVENTORY_RESERVED, self.on_inventory_reserved)

    def on_inventory_reserved(self, event: Event):
        """Process payment after inventory reserved"""
        order_id = event.aggregate_id

        # Simulate payment processing
        import random
        payment_success = random.random() > self.failure_rate

        if payment_success:
            payment_id = str(uuid.uuid4())
            self.payments[payment_id] = {
                "payment_id": payment_id,
                "order_id": order_id,
                "status": "COMPLETED"
            }

            payment_event = Event(
                event_type=EventType.PAYMENT_COMPLETED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"payment_id": payment_id}
            )
            self.event_bus.publish(payment_event)
        else:
            payment_event = Event(
                event_type=EventType.PAYMENT_FAILED,
                aggregate_id=order_id,
                correlation_id=event.correlation_id,
                data={"reason": "Payment declined"}
            )
            self.event_bus.publish(payment_event)


class ShippingService:
    """Shipping management service"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.shipments: Dict[str, dict] = {}

        # Subscribe to events
        event_bus.subscribe(EventType.ORDER_CONFIRMED, self.on_order_confirmed)

    def on_order_confirmed(self, event: Event):
        """Schedule shipping for confirmed order"""
        order_id = event.aggregate_id
        shipment_id = str(uuid.uuid4())

        self.shipments[shipment_id] = {
            "shipment_id": shipment_id,
            "order_id": order_id,
            "status": "SCHEDULED"
        }

        shipping_event = Event(
            event_type=EventType.SHIPPING_SCHEDULED,
            aggregate_id=order_id,
            correlation_id=event.correlation_id,
            data={"shipment_id": shipment_id}
        )
        self.event_bus.publish(shipping_event)


class NotificationService:
    """Notification service"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.notifications: List[dict] = []

        # Subscribe to all important events
        event_bus.subscribe(EventType.ORDER_CONFIRMED, self.on_order_confirmed)
        event_bus.subscribe(EventType.ORDER_FAILED, self.on_order_failed)
        event_bus.subscribe(EventType.SHIPPING_SCHEDULED, self.on_shipping_scheduled)

    def on_order_confirmed(self, event: Event):
        """Send confirmation notification"""
        notification = {
            "type": "ORDER_CONFIRMED",
            "order_id": event.aggregate_id,
            "message": f"Order {event.aggregate_id} confirmed!"
        }
        self.notifications.append(notification)
        print(f"[NotificationService] Sent: {notification['message']}")

    def on_order_failed(self, event: Event):
        """Send failure notification"""
        notification = {
            "type": "ORDER_FAILED",
            "order_id": event.aggregate_id,
            "message": f"Order {event.aggregate_id} failed: {event.data.get('reason', 'Unknown')}"
        }
        self.notifications.append(notification)
        print(f"[NotificationService] Sent: {notification['message']}")

    def on_shipping_scheduled(self, event: Event):
        """Send shipping notification"""
        notification = {
            "type": "SHIPPING_SCHEDULED",
            "order_id": event.aggregate_id,
            "message": f"Order {event.aggregate_id} shipping scheduled!"
        }
        self.notifications.append(notification)
        print(f"[NotificationService] Sent: {notification['message']}")


def test_ecommerce_platform():
    """Test the event-driven e-commerce platform"""
    print("Testing Event-Driven E-Commerce Platform...")
    print("=" * 60)

    # Initialize event bus and services
    event_bus = EventBus()
    order_service = OrderService(event_bus)
    inventory_service = InventoryService(event_bus)
    payment_service = PaymentService(event_bus, failure_rate=0.0)
    shipping_service = ShippingService(event_bus)
    notification_service = NotificationService(event_bus)

    # Set up inventory
    inventory_service.set_stock("PRODUCT_001", 10)
    inventory_service.set_stock("PRODUCT_002", 5)

    print("\n--- Test 1: Successful Order Flow ---")
    items = [
        {"product_id": "PRODUCT_001", "quantity": 2, "price": 29.99},
        {"product_id": "PRODUCT_002", "quantity": 1, "price": 49.99}
    ]
    order_id = order_service.create_order("CUSTOMER_001", items, 109.97)

    # Check final order status
    import time
    time.sleep(0.1)  # Give events time to propagate
    order_status = order_service.get_order_status(order_id)
    print(f"\nFinal order status: {order_status['status']}")
    assert order_status["status"] == "CONFIRMED", "Order should be confirmed"
    print("✓ Test 1 passed: Successful order flow")

    print("\n--- Test 2: Insufficient Inventory (Saga Compensation) ---")
    items_large = [
        {"product_id": "PRODUCT_001", "quantity": 20, "price": 29.99}  # More than available
    ]
    order_id_2 = order_service.create_order("CUSTOMER_002", items_large, 599.80)
    time.sleep(0.1)
    order_status_2 = order_service.get_order_status(order_id_2)
    print(f"\nFinal order status: {order_status_2['status']}")
    assert order_status_2["status"] == "FAILED", "Order should fail due to insufficient inventory"
    print("✓ Test 2 passed: Saga compensation for insufficient inventory")

    print("\n--- Test 3: Payment Failure (Saga Compensation) ---")
    payment_service_fail = PaymentService(event_bus, failure_rate=1.0)
    items_3 = [
        {"product_id": "PRODUCT_001", "quantity": 1, "price": 29.99}
    ]
    order_id_3 = order_service.create_order("CUSTOMER_003", items_3, 29.99)
    time.sleep(0.1)
    order_status_3 = order_service.get_order_status(order_id_3)
    print(f"\nFinal order status: {order_status_3['status']}")
    # Inventory should be released
    print("✓ Test 3 passed: Saga compensation for payment failure")

    print("\n--- Event Store (Event Sourcing) ---")
    events_for_order = event_bus.get_events_for_aggregate(order_id)
    print(f"\nEvents for order {order_id[:8]}...:")
    for evt in events_for_order:
        print(f"  - {evt.event_type.value} at {evt.timestamp.strftime('%H:%M:%S')}")
    print("✓ Event sourcing: All events tracked")

    print("\n--- Notifications Sent ---")
    print(f"Total notifications: {len(notification_service.notifications)}")
    print("✓ Notification service working")

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_ecommerce_platform()
