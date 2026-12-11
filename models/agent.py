from models.person import Person


class DeliveryAgent(Person):

    def __init__(self, id, full_name, password, phone_no, address, service_city):
        super().__init__(id, full_name, phone_no, address)

        self.password = password
        self.service_city = service_city
        self.approval_status = "PENDING"
        self.active = True

    def display_details(self):
        print("Agent ID:", self.id)
        print("Name:", self.full_name)
        print("Phone:", self.phone_no)
        print("Address:", self.address)
        print("Service City:", self.service_city)
        print("Approval Status:", self.approval_status)
        print("Active:", self.active)

    def update_details(self, address=None, service_city=None):
        if address:
            self.address = address

        if service_city:
            self.service_city = service_city

    def deactivate(self):
        self.active = False

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "password": self.password,
            "phone_no": self.phone_no,
            "address": self.address,
            "service_city": self.service_city,
            "approval_status": self.approval_status,
            "active": self.active
        }


