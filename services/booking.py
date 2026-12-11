
from models.shipment import Shipment

from database.mongodbconnection import shipments_collection
from database.mysqlconnection import mydb

from services.pricing import PricingService


class ShipmentBooking:

    def __init__(self):

        self.shipment_collection = shipments_collection
        self.pricing_service = PricingService()

    # Generate tracking ID from MongoDB
    def generate_tracking_id(self):

        shipments = self.shipment_collection.find(
            {},
            {"tracking_id": 1, "_id": 0}
        )

        numbers = [
            int(item["tracking_id"][3:])
            for item in shipments
            if item.get("tracking_id", "").startswith("SHP")
            and item["tracking_id"][3:].isdigit()
        ]

        next_number = max(numbers, default=0) + 1

        return f"SHP{next_number:06d}"

    # Validate customers from MySQL
    def validate_customers(self, sender_id, receiver_id):

        cursor = mydb.cursor()

        try:

            cursor.execute(
                """
                SELECT id
                FROM customers
                WHERE id IN (%s, %s)
                AND active = 1
                """,
                (sender_id, receiver_id)
            )

            customers = cursor.fetchall()

            customer_ids = {
                customer[0]
                for customer in customers
            }

            if sender_id not in customer_ids:
                raise ValueError(
                    "Invalid or inactive sender ID"
                )

            if receiver_id not in customer_ids:
                raise ValueError(
                    "Invalid or inactive receiver ID"
                )

        finally:
            cursor.close()

    # Book shipment
    def book_shipment(
        self,
        sender_id,
        receiver_id,
        origin,
        destination,
        parcel_description,
        weight,
        service_type,
        zone,
        is_fragile=False
    ):

        # Step 1: Validate customers
        self.validate_customers(sender_id, receiver_id)

        # Step 2: Validate weight
        weight = float(weight)

        if weight <= 0:
            raise ValueError(
                "Weight must be greater than zero"
            )

        # Step 3: Validate service type
        service_type = service_type.title()

        if service_type not in ["Standard", "Express"]:
            raise ValueError(
                "Invalid service type"
            )

        # Step 4: Calculate shipment charges
        charge_breakdown = self.pricing_service.calculate_price(
            weight,
            service_type,
            zone,
            is_fragile
        )

        # Step 5: Generate tracking ID
        tracking_id = self.generate_tracking_id()

        # Step 6: Create shipment object
        shipment = Shipment(
            tracking_id,
            sender_id,
            receiver_id,
            origin,
            destination,
            parcel_description,
            weight,
            service_type,
            zone,
            is_fragile
        )

        shipment.charge_breakdown = charge_breakdown

        # Step 7: Save shipment directly in MongoDB
        self.shipment_collection.insert_one(
            shipment.to_dict()
        )

        return shipment
