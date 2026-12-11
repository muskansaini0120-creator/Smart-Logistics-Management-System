
from models.agent import DeliveryAgent
from datetime import datetime

from database.mongodbconnection import (
    agents_collection,
    shipments_collection,
    events_collection
)


class AgentService:

    def __init__(self):
        self.agent_collection = agents_collection
        self.shipment_collection = shipments_collection
        self.event_collection = events_collection

    # GENERATE AGENT ID
    def generate_agent_id(self):

        agents = self.agent_collection.find(
            {},
            {"id": 1, "_id": 0}
        )

        numbers = [
            int(agent["id"][2:])
            for agent in agents
            if agent.get("id", "").startswith("AG")
            and agent["id"][2:].isdigit()
        ]

        next_number = max(numbers, default=0) + 1

        return f"AG{next_number:04d}"

    # AGENT REGISTRATION
    def register_agent(
        self,
        full_name,
        password,
        phone_no,
        address,
        service_city
    ):

        phone_no = str(phone_no)

        if not full_name.strip():
            raise ValueError("Agent name cannot be empty")

        if not password.strip():
            raise ValueError("Password cannot be empty")

        if not phone_no.isdigit() or len(phone_no) != 10:
            raise ValueError("Phone number must contain 10 digits")

        existing_agent = self.agent_collection.find_one(
            {"phone_no": phone_no}
        )

        if existing_agent:
            raise ValueError("Agent phone number already exists")

        agent_id = self.generate_agent_id()

        agent = DeliveryAgent(
            agent_id,
            full_name,
            password,
            phone_no,
            address,
            service_city
        )

        self.agent_collection.insert_one(agent.to_dict())

        return agent

    # AGENT LOGIN
    def login_agent(self, agent_id, password):

        agent = self.get_agent(agent_id)

        if agent.get("password") != password:
            raise ValueError("Incorrect password")

        approval_status = agent.get(
            "approval_status", "PENDING"
        ).upper()

        if approval_status == "PENDING":
            raise ValueError("Your account is waiting for approval")

        if approval_status == "REJECTED":
            raise ValueError("Your registration has been rejected")

        if approval_status != "APPROVED":
            raise ValueError("Invalid agent approval status")

        if not agent.get("active", False):
            raise ValueError("Your account is inactive")

        return agent

    # CHECK APPROVAL STATUS
    def check_approval_status(self, agent_id):

        agent = self.get_agent(agent_id)

        return agent.get("approval_status", "PENDING")

    # APPROVE AGENT
    def approve_agent(self, agent_id):

        result = self.agent_collection.update_one(
            {"id": agent_id},
            {
                "$set": {
                    "approval_status": "APPROVED"
                }
            }
        )

        if result.matched_count == 0:
            raise ValueError("Agent not found")

        return True

    # REJECT AGENT
    def reject_agent(self, agent_id):

        result = self.agent_collection.update_one(
            {"id": agent_id},
            {
                "$set": {
                    "approval_status": "REJECTED"
                }
            }
        )

        if result.matched_count == 0:
            raise ValueError("Agent not found")

        return True

    # GET SINGLE AGENT
    def get_agent(self, agent_id):

        agent = self.agent_collection.find_one(
            {"id": agent_id},
            {"_id": 0}
        )

        if agent is None:
            raise ValueError("Agent not found")

        return agent

    # GET ALL AGENTS
    def get_all_agents(self):

        return list(
            self.agent_collection.find(
                {},
                {"_id": 0}
            )
        )

    # DEACTIVATE AGENT
    def deactivate_agent(self, agent_id):

        result = self.agent_collection.update_one(
            {"id": agent_id},
            {"$set": {"active": False}}
        )

        if result.matched_count == 0:
            raise ValueError("Agent not found")

        return True

    # ACTIVATE AGENT
    def activate_agent(self, agent_id):

        result = self.agent_collection.update_one(
            {"id": agent_id},
            {"$set": {"active": True}}
        )

        if result.matched_count == 0:
            raise ValueError("Agent not found")

        return True

    # ASSIGN AGENT TO SHIPMENT
    def assign_agent(
        self,
        tracking_id,
        agent_id,
        reason="Initial assignment"
    ):

        # STEP 1: GET AGENT FROM MONGODB
        agent = self.get_agent(agent_id)

        if not agent.get("active", False):
            raise ValueError("Cannot assign an inactive agent")

        approval_status = agent.get(
            "approval_status", "PENDING"
        ).upper()

        if approval_status != "APPROVED":
            raise ValueError(
                f"Cannot assign an unapproved agent. "
                f"Current status: {approval_status}"
            )

        # STEP 2: FIND SHIPMENT
        shipment = self.shipment_collection.find_one(
            {"tracking_id": tracking_id},
            {"_id": 0}
        )

        if shipment is None:
            raise ValueError("Shipment not found")

        # STEP 3: CHECK SHIPMENT STATUS
        non_assignable_statuses = [
            "RETURN_INITIATED",
            "RETURN_IN_TRANSIT",
            "RETURNED_TO_SENDER",
            "DELIVERED",
            "CANCELLED"
        ]

        if shipment.get("status") in non_assignable_statuses:
            raise ValueError(
                "Cannot assign agent to a completed or return shipment"
            )

        # STEP 4: GET PREVIOUS AGENT
        old_agent_id = shipment.get("assigned_agent_id")

        # STEP 5: UPDATE SHIPMENT
        result = self.shipment_collection.update_one(
            {"tracking_id": tracking_id},
            {
                "$set": {
                    "assigned_agent_id": agent_id
                }
            }
        )

        if result.matched_count == 0:
            raise ValueError("Shipment not found")

        # STEP 6: SAVE ASSIGNMENT EVENT
        event = {
            "tracking_id": tracking_id,
            "event_type": "AGENT_ASSIGNED",
            "old_agent_id": old_agent_id,
            "new_agent_id": agent_id,
            "actor": "Admin",
            "timestamp": datetime.now().isoformat(),
            "remarks": reason
        }

        self.event_collection.insert_one(event)

        # STEP 7: RETURN UPDATED SHIPMENT
        return self.shipment_collection.find_one(
            {"tracking_id": tracking_id},
            {"_id": 0}
        )
