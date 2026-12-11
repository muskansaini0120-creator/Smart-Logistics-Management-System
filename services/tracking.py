
from datetime import datetime

from database.mongodbconnection import (
    shipments_collection,
    events_collection,
    agents_collection
)

from services.attempts import DeliveryAttemptService

from utils.exceptions import (
    ShipmentNotFoundError,
    InvalidStatusTransitionError,
    AgentUnavailableError
)


class TrackingService:

    def __init__(self):

        self.shipment_collection = shipments_collection
        self.events_collection = events_collection
        self.agent_collection = agents_collection

        self.attempt_service = DeliveryAttemptService()

    # Find shipment directly from MongoDB
    def get_shipment(self, tracking_id):

        shipment = self.shipment_collection.find_one(
            {"tracking_id": tracking_id},
            {"_id": 0}
        )

        if not shipment:

            raise ShipmentNotFoundError(
                f"Shipment {tracking_id} not found"
            )

        return shipment

    # Validate assigned agent from MongoDB
    def get_active_assigned_agent(self, shipment):

        agent_id = shipment.get("assigned_agent_id")

        if not agent_id:

            raise AgentUnavailableError(
                "No agent assigned to this shipment"
            )

        agent = self.agent_collection.find_one(
            {"id": agent_id},
            {"_id": 0}
        )

        if not agent:

            raise AgentUnavailableError(
                "Assigned agent not found"
            )

        if not agent.get("active", True):

            raise AgentUnavailableError(
                "Assigned agent is inactive"
            )

        return agent

    # Update shipment status
    def update_status(
        self,
        tracking_id,
        new_status,
        actor="System",
        remarks="",
        agent_id=None,
        recipient_name=None
    ):

        #  Find shipment from MongoDB
        shipment = self.get_shipment(tracking_id)

        old_status = shipment["status"]

        #  Allowed transitions
        allowed_transitions = {
            "BOOKED": ["PICKED_UP", "CANCELLED"],
            "PICKED_UP": ["IN_TRANSIT"],
            "IN_TRANSIT": ["OUT_FOR_DELIVERY"],
            "OUT_FOR_DELIVERY": ["DELIVERED", "DELIVERY_FAILED"],
            "DELIVERY_FAILED": ["OUT_FOR_DELIVERY"],
            "RETURN_INITIATED": ["RETURN_IN_TRANSIT"],
            "RETURN_IN_TRANSIT": ["RETURNED_TO_SENDER"]
        }

        if new_status not in allowed_transitions.get(old_status, []):

            raise InvalidStatusTransitionError(
                f"Invalid status transition: {old_status} to {new_status}"
            )

        #  Validate agent
        if new_status in [
            "OUT_FOR_DELIVERY",
            "DELIVERY_FAILED",
            "DELIVERED"
        ]:

            assigned_agent = self.get_active_assigned_agent(shipment)

            if agent_id is not None and agent_id != assigned_agent["id"]:

                raise AgentUnavailableError(
                    "Only the assigned agent can update delivery status"
                )

            agent_id = assigned_agent["id"]

        #  Validate successful delivery
        if new_status == "DELIVERED":

            if not recipient_name or not recipient_name.strip():

                raise ValueError(
                    "Recipient name is required for successful delivery"
                )

            self.attempt_service.record_attempt(
                tracking_id=tracking_id,
                agent_id=agent_id,
                outcome="SUCCESS",
                reason="Delivered successfully"
            )

        #  Record failed delivery
        if new_status == "DELIVERY_FAILED":

            self.attempt_service.record_attempt(
                tracking_id=tracking_id,
                agent_id=agent_id,
                outcome="FAILED",
                reason=remarks
            )

            failed_count = self.attempt_service.get_failed_attempt_count(
                tracking_id
            )

            if failed_count >= self.attempt_service.MAX_ATTEMPTS:

                new_status = "RETURN_INITIATED"

        #  Prepare shipment update
        update_data = {
            "status": new_status
        }

        if new_status == "DELIVERED":

            update_data["recipient_name"] = recipient_name.strip()

            update_data["delivered_at"] = datetime.now().isoformat()

        #  Update shipment in MongoDB
        result = self.shipment_collection.update_one(
            {"tracking_id": tracking_id},
            {"$set": update_data}
        )

        if result.matched_count == 0:

            raise ShipmentNotFoundError(
                f"Shipment {tracking_id} not found"
            )

        # Save tracking event in MongoDB
        event = {
            "tracking_id": tracking_id,
            "old_status": old_status,
            "new_status": new_status,
            "actor": actor,
            "agent_id": agent_id,
            "timestamp": datetime.now().isoformat(),
            "remarks": remarks
        }

        self.events_collection.insert_one(event)

        #  Return updated shipment
        return self.get_shipment(tracking_id)

    # Get tracking history from MongoDB
    def get_tracking_history(self, tracking_id):

        events = self.events_collection.find(
            {"tracking_id": tracking_id},
            {"_id": 0}
        ).sort("timestamp", 1)

        return list(events)
