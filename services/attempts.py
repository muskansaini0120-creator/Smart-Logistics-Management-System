
from datetime import datetime

from database.mongodbconnection import attempts_collection

from utils.exceptions import DeliveryAttemptLimitError


class DeliveryAttemptService:

    MAX_ATTEMPTS = 3

    def __init__(self):

        self.attempt_collection = attempts_collection

    # Record delivery attempt in MongoDB
    def record_attempt(
        self,
        tracking_id,
        agent_id,
        outcome,
        reason=""
    ):

        if outcome not in ["SUCCESS", "FAILED"]:

            raise ValueError("Invalid attempt outcome")

        # Get previous attempts from MongoDB
        shipment_attempts = list(
            self.attempt_collection.find(
                {"tracking_id": tracking_id}
            )
        )

        # Count failed attempts
        failed_count = sum(
            1 for attempt in shipment_attempts
            if attempt["outcome"] == "FAILED"
        )

        # Validate maximum failed attempts
        if outcome == "FAILED" and failed_count >= self.MAX_ATTEMPTS:

            raise DeliveryAttemptLimitError(
                "Maximum 3 failed delivery attempts reached"
            )

        # Generate attempt number
        attempt_number = len(shipment_attempts) + 1

        # Create new attempt
        new_attempt = {
            "tracking_id": tracking_id,
            "attempt_number": attempt_number,
            "agent_id": agent_id,
            "outcome": outcome,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }

        # Insert directly into MongoDB
        self.attempt_collection.insert_one(new_attempt)

        return new_attempt

    # Get attempt history from MongoDB
    def get_attempt_history(self, tracking_id):

        attempts = self.attempt_collection.find(
            {"tracking_id": tracking_id},
            {"_id": 0}
        ).sort("attempt_number", 1)

        return list(attempts)

    # Get failed attempt count from MongoDB
    def get_failed_attempt_count(self, tracking_id):

        failed_count = self.attempt_collection.count_documents(
            {
                "tracking_id": tracking_id,
                "outcome": "FAILED"
            }
        )

        return failed_count
