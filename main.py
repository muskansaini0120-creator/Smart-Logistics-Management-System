from database.mongodbconnection import shipments_collection
import services.booking as booking

from services.customer_service import CustomerService
from services.agent_service import AgentService
from services.tracking import TrackingService
from services.attempts import DeliveryAttemptService
from services.reports import ReportService




booking_service = booking.ShipmentBooking()
customer_service = CustomerService()
agent_service = AgentService()
tracking_service = TrackingService()
attempt_service = DeliveryAttemptService()
report_service = ReportService()



# CUSTOMER FUNCTIONS
 


def register_customer():

    print("\n--- REGISTER CUSTOMER ---")

    name = input("Enter customer name: ")
    password = input("Create password: ")
    
    phone = input("Enter phone number: ")
    address = input("Enter address: ")
    city = input("Enter city: ")
    pin_code = input("Enter pin code: ")

    customer = customer_service.register_customer(
        name, password, phone, address, city, pin_code
    )

    print("Customer registered successfully!")
    print("Customer ID:", customer.id)


def customer_login():

    print("\n--- CUSTOMER LOGIN ---")

    phone = input("Enter phone number: ")
    password = input("Enter password: ")

    customer = customer_service.login_customer(phone, password)

    print("\nLogin successful!")
    print("Welcome,", customer["full_name"])
    print("Customer ID:", customer["id"])

    customer_dashboard(customer)




def customer_menu():

    while True:
        print("\n========== CUSTOMER MENU ==========")
        print("1. Register Customer")
        print("2. Customer Login")
        print("0. Back")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                register_customer()
            elif choice == "2":
                customer_login()
            elif choice == "0":
                break
            else:
                print("Invalid choice!")

        except ValueError as error:
            print("Input Error:", error)
        except Exception as error:
            print("Error:", error)


# CUSTOMER DASHBOARD

def view_customer_profile(customer):

    details = customer_service.get_customer(customer["id"])

    print("\n========== MY PROFILE ==========")
    print("Customer ID:", details["id"])
    print("Name:", details["full_name"])
    print("Phone:", details["phone_no"])
    print("Address:", details["address"])
    print("City:", details["city"])
    print("Pin Code:", details["pin_code"])
    print("Active:", details.get("active"))




def book_customer_parcel(customer):

    print("\n========== BOOK / ADD NEW PARCEL ==========")

    sender_id = customer["id"]

    print("Sender Customer ID:", sender_id)

    receiver_id = input("Enter receiver customer ID: ")
    origin = input("Enter origin: ")
    destination = input("Enter destination: ")
    description = input("Enter parcel description: ")

    weight = float(input("Enter parcel weight (kg): "))

    if weight <= 0:
        raise ValueError("Weight must be greater than zero.")

    service_type = input(
        "Service type (Standard/Express): "
    ).strip().title()

    zone = input(
        "Zone (Local/Within State/Interstate): "
    ).strip().title()

    fragile_input = input(
        "Is parcel fragile? (yes/no): "
    ).strip().lower()

    if fragile_input not in ["yes", "no"]:
        raise ValueError("Please enter yes or no.")

    is_fragile = fragile_input == "yes"

    shipment = booking_service.book_shipment(
        sender_id,
        receiver_id,
        origin,
        destination,
        description,
        weight,
        service_type,
        zone,
        is_fragile
    )

    print("\nParcel booked successfully!")
    print("Tracking ID:", shipment.tracking_id)
    print("Sender ID:", shipment.sender_id)
    print("Receiver ID:", shipment.receiver_id)
    print("Status:", shipment.status)
    print("Total Charges: Rs.", shipment.charge_breakdown["total"])




def view_customer_parcels(customer):

    print("\n========== MY PARCEL DETAILS ==========")

    my_shipments = list(
        shipments_collection.find(
            {
                "$or": [
                    {"sender_id": customer["id"]},
                    {"receiver_id": customer["id"]}
                ]
            },
            {"_id": 0}
        )
    )

    if not my_shipments:
        print("No parcels found.")
        return

    for shipment in my_shipments:

        print("\nTracking ID:", shipment["tracking_id"])
        print("Sender ID:", shipment["sender_id"])
        print("Receiver ID:", shipment["receiver_id"])
        print("Origin:", shipment["origin"])
        print("Destination:", shipment["destination"])
        print("Description:", shipment["parcel_description"])
        print("Weight:", shipment["weight"], "kg")
        print("Service:", shipment["service_type"])
        print("Status:", shipment["status"])




def track_customer_shipment(customer):

    print("\n========== TRACK MY SHIPMENT ==========")

    my_shipments = list(
        shipments_collection.find(
            {
                "$or": [
                    {"sender_id": customer["id"]},
                    {"receiver_id": customer["id"]}
                ]
            },
            {"_id": 0}
        )
    )

    if not my_shipments:
        print("No parcels found.")
        return

    print("\nYour Shipments:")

    for shipment in my_shipments:
        print(
            shipment["tracking_id"],
            "|",
            shipment["origin"],
            "->",
            shipment["destination"],
            "|",
            shipment["status"]
        )

    tracking_id = input("\nEnter Tracking ID: ").strip()

    selected = next(
        (
            shipment for shipment in my_shipments
            if shipment["tracking_id"] == tracking_id
        ),
        None
    )

    if selected is None:
        print("Invalid Tracking ID or this parcel does not belong to you.")
        return

    shipment, _ = tracking_service.get_shipment(tracking_id)

    print("\nTracking ID:", shipment["tracking_id"])
    print("Current Status:", shipment["status"])
    print("Origin:", shipment["origin"])
    print("Destination:", shipment["destination"])

    history = tracking_service.get_tracking_history(tracking_id)

    print("\n========== TRACKING HISTORY ==========")

    if not history:
        print("No tracking history available.")

    else:
        for event in history:
            print(
                event.get("old_status"),
                "->",
                event.get("new_status"),
                "|",
                event.get("timestamp"),
                "|",
                event.get("remarks", "")
            )




def customer_dashboard(customer):

    while True:

        print("\n========== CUSTOMER DASHBOARD ==========")
        print("1. View My Profile")
        print("2. Book / Add New Parcel")
        print("3. View My Parcel Details")
        print("4. Track My Shipment")
        print("0. Logout")

        choice = input("\nEnter your choice: ")

        try:

            if choice == "1":
                view_customer_profile(customer)

            elif choice == "2":
                book_customer_parcel(customer)

            elif choice == "3":
                view_customer_parcels(customer)

            elif choice == "4":
                track_customer_shipment(customer)

            elif choice == "0":
                print("Customer logged out successfully.")
                break

            else:
                print("Invalid choice!")

        except ValueError as error:
            print("Input Error:", error)

        except Exception as error:
            print("Error:", error)



# DELIVERY AGENT FUNCTIONS


def register_agent():
    print("\n--- REGISTER DELIVERY AGENT ---")

    name = input("Enter agent name: ")
    password = input("Create password: ")
    phone = input("Enter phone number: ")
    address = input("Enter address: ")
    city = input("Enter service city: ")

    agent = agent_service.register_agent(
        name, password, phone, address, city
    )

    print("\nAgent registered successfully!")
    print("Agent ID:", agent.id)
    print("Approval Status: PENDING")
    print("Please wait for admin approval.")


def check_agent_approval():
    print("\n--- CHECK APPROVAL STATUS ---")

    agent_id = input("Enter Agent ID: ")

    status = agent_service.check_approval_status(agent_id)

    print("Your Approval Status:", status)


def agent_login():
    print("\n--- DELIVERY AGENT LOGIN ---")

    agent_id = input("Enter Agent ID: ")
    password = input("Enter Password: ")

    agent = agent_service.login_agent(agent_id, password)

    print("\nLogin successful!")
    print("Welcome", agent["full_name"])

    agent_dashboard(agent)


def view_agent_profile(agent):
    details = agent_service.get_agent(agent["id"])

    print("\n--- MY PROFILE ---")
    print("Agent ID:", details["id"])
    print("Name:", details["full_name"])
    print("Phone:", details["phone_no"])
    print("Address:", details["address"])
    print("Service City:", details["service_city"])
    print("Approval Status:", details.get("approval_status"))
    print("Active:", details.get("active"))


def view_assigned_parcels(agent):

    print("\n--- MY ASSIGNED PARCELS ---")

    assigned_shipments = list(
        shipments_collection.find(
            {"assigned_agent_id": agent["id"]},
            {"_id": 0}
        )
    )

    if not assigned_shipments:
        print("No parcels assigned to you.")
        return

    for shipment in assigned_shipments:
        print("\nTracking ID:", shipment["tracking_id"])
        print("Origin:", shipment["origin"])
        print("Destination:", shipment["destination"])
        print("Status:", shipment["status"])


def track_assigned_parcel(agent):
    print("\n--- TRACK MY ASSIGNED PARCEL ---")

    tracking_id = input("Enter Tracking ID: ")

    shipment, _ = tracking_service.get_shipment(tracking_id)

    # Agent can access only their own assigned parcel
    if shipment.get("assigned_agent_id") != agent["id"]:
        print("This parcel is not assigned to you.")
        return

    print("\nTracking ID:", shipment["tracking_id"])
    print("Origin:", shipment["origin"])
    print("Destination:", shipment["destination"])
    print("Current Status:", shipment["status"])

    history = tracking_service.get_tracking_history(tracking_id)

    print("\nTracking History:")

    if not history:
        print("No tracking history available.")
    else:
        for event in history:
            print(
                event.get("old_status"),
                "->",
                event.get("new_status"),
                "|",
                event.get("timestamp"),
                "|",
                event.get("remarks", "")
            )


def agent_dashboard(agent):
    while True:
        print("\n========== AGENT DASHBOARD ==========")
        print("1. View My Profile")
        print("2. View Assigned Parcels")
        print("3. Track Assigned Parcel")
        print("0. Logout")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                view_agent_profile(agent)

            elif choice == "2":
                view_assigned_parcels(agent)

            elif choice == "3":
                track_assigned_parcel(agent)

            elif choice == "0":
                print("Logged out successfully.")
                break

            else:
                print("Invalid choice!")

        except ValueError as error:
            print("Input Error:", error)

        except Exception as error:
            print("Error:", error)


def delivery_agent_menu():
    while True:
        print("\n========== DELIVERY AGENT ==========")
        print("1. Register")
        print("2. Login")
        print("3. Check Approval Status")
        print("0. Back")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                register_agent()

            elif choice == "2":
                agent_login()

            elif choice == "3":
                check_agent_approval()

            elif choice == "0":
                break

            else:
                print("Invalid choice!")

        except ValueError as error:
            print("Input Error:", error)

        except Exception as error:
            print("Error:", error)


def view_all_agents():

    print("\n--- ALL DELIVERY AGENTS ---")

    agents = agent_service.get_all_agents()

    if not agents:
        print("No agents found.")
        return

    for agent in agents:
        print("\nAgent ID:", agent["id"])
        print("Name:", agent["full_name"])
        print("Phone:", agent["phone_no"])
        print("Service City:", agent["service_city"])
        print("Approval Status:", agent.get("approval_status"))
        print("Active:", agent.get("active"))


def approve_delivery_agent():

    print("\n--- APPROVE DELIVERY AGENT ---")

    view_all_agents()

    agent_id = input("\nEnter Agent ID to approve: ").strip()

    agent_service.approve_agent(agent_id)

    print("Agent approved successfully!")


def reject_delivery_agent():

    print("\n--- REJECT DELIVERY AGENT ---")

    view_all_agents()

    agent_id = input("\nEnter Agent ID to reject: ").strip()

    agent_service.reject_agent(agent_id)

    print("Agent rejected successfully!")


# ADMIN FUNCTIONS


def book_shipment():
    print("\n--- BOOK SHIPMENT ---")

    sender_id = input("Enter sender customer ID: ")
    receiver_id = input("Enter receiver customer ID: ")
    origin = input("Enter origin: ")
    destination = input("Enter destination: ")
    description = input("Enter parcel description: ")

    weight = float(input("Enter parcel weight (kg): "))

    if weight <= 0:
        print("Weight must be greater than zero.")
        return

    service_type = input("Service type (Standard/Express): ")
    zone = input("Zone (Local/Within State/Interstate): ")

    fragile_input = input("Is parcel fragile? (yes/no): ").strip().lower()
    is_fragile = fragile_input == "yes"

    shipment = booking_service.book_shipment(
        sender_id,
        receiver_id,
        origin,
        destination,
        description,
        weight,
        service_type,
        zone,
        is_fragile
    )

    print("\nShipment booked successfully!")
    print("Tracking ID:", shipment.tracking_id)
    print("Status:", shipment.status)
    print("Total Charges: Rs.", shipment.charge_breakdown["total"])


def assign_agent():
    print("\n--- ASSIGN DELIVERY AGENT ---")

    tracking_id = input("Enter tracking ID: ")
    agent_id = input("Enter agent ID: ")
    reason = input("Enter assignment reason: ")

    shipment = agent_service.assign_agent(
        tracking_id, agent_id, reason
    )

    print("\nAgent assigned successfully!")
    print("Tracking ID:", shipment["tracking_id"])
    print("Assigned Agent:", shipment["assigned_agent_id"])


def track_shipment():
    print("\n--- TRACK SHIPMENT ---")

    tracking_id = input("Enter tracking ID: ")

    shipment, _ = tracking_service.get_shipment(tracking_id)

    print("\nShipment Details")
    print("Tracking ID:", shipment["tracking_id"])
    print("Sender ID:", shipment["sender_id"])
    print("Receiver ID:", shipment["receiver_id"])
    print("Origin:", shipment["origin"])
    print("Destination:", shipment["destination"])
    print("Status:", shipment["status"])
    print("Assigned Agent:", shipment.get("assigned_agent_id"))

    print("\nTracking History:")

    history = tracking_service.get_tracking_history(tracking_id)

    if not history:
        print("No tracking history available.")
    else:
        for event in history:
            print(
                event.get("old_status"),
                "->",
                event.get("new_status"),
                "|",
                event.get("timestamp"),
                "|",
                event.get("remarks", "")
            )


def update_shipment_status():
    print("\n--- UPDATE SHIPMENT STATUS ---")

    tracking_id = input("Enter tracking ID: ")

    print("\nAvailable statuses:")
    print("1. PICKED_UP")
    print("2. IN_TRANSIT")
    print("3. OUT_FOR_DELIVERY")
    print("4. DELIVERED")
    print("5. DELIVERY_FAILED")
    print("6. CANCELLED")
    print("7. RETURN_IN_TRANSIT")
    print("8. RETURNED_TO_SENDER")

    status_options = {
        "1": "PICKED_UP",
        "2": "IN_TRANSIT",
        "3": "OUT_FOR_DELIVERY",
        "4": "DELIVERED",
        "5": "DELIVERY_FAILED",
        "6": "CANCELLED",
        "7": "RETURN_IN_TRANSIT",
        "8": "RETURNED_TO_SENDER"
    }

    choice = input("Choose new status: ")

    if choice not in status_options:
        print("Invalid choice!")
        return

    new_status = status_options[choice]

    remarks = input("Enter remarks: ")
    actor = input("Enter your name/role: ") or "Admin"

    recipient_name = None

    if new_status == "DELIVERED":
        recipient_name = input("Enter recipient name: ")

    shipment = tracking_service.update_status(
        tracking_id=tracking_id,
        new_status=new_status,
        actor=actor,
        remarks=remarks,
        recipient_name=recipient_name
    )

    print("\nShipment status updated!")
    print("Current Status:", shipment["status"])


def show_attempt_history():
    print("\n--- DELIVERY ATTEMPT HISTORY ---")

    tracking_id = input("Enter tracking ID: ")

    history = attempt_service.get_attempt_history(tracking_id)

    if not history:
        print("No delivery attempts found.")
        return

    for attempt in history:
        print("\nAttempt Number:", attempt["attempt_number"])
        print("Agent ID:", attempt["agent_id"])
        print("Outcome:", attempt["outcome"])
        print("Reason:", attempt["reason"])
        print("Time:", attempt["timestamp"])


def show_reports():
    print("\n--- REPORTS ---")

    print("\nDaily Report:")
    print(report_service.get_daily_report())

    print("\nTotal Revenue:")
    
    print("Rs.", report_service.get_revenue())

    print("\nShipment Status Summary:")
    print(report_service.get_status_summary())

    print("\nDelivery Success Rate:")
    print(report_service.get_delivery_success_rate(), "%")

    print("\nAgent-wise Deliveries:")
    print(report_service.get_agent_wise_deliveries())

    print("\nAverage Delivery Time:")
    print(report_service.get_average_delivery_time(), "hours")


def export_reports():
    print("\n--- EXPORT REPORTS ---")

    csv_file = report_service.export_csv()
    txt_file = report_service.export_txt()
    attempts_file = report_service.export_attempts_csv()

    print("\nAll reports exported successfully!")
    print("1. Shipments CSV:", csv_file)
    print("2. Daily Report TXT:", txt_file)
    print("3. Delivery Attempts CSV:", attempts_file)



def admin_menu():

    while True:

        print("\n========== ADMIN MENU ==========")

        print("1. Register Customer")
        print("2. Register Delivery Agent")
        print("3. Approve Delivery Agent")
        print("4. Reject Delivery Agent")
        print("5. View All Agents")
        print("6. Book Shipment")
        print("7. Assign Agent")
        print("8. Track Shipment")
        print("9. Update Shipment Status")
        print("10. Delivery Attempt History")
        print("11. View Reports")
        print("12. Export Reports")
        print("0. Back")

        choice = input("\nEnter your choice: ")

        try:

            if choice == "1":
                register_customer()

            elif choice == "2":
                register_agent()

            elif choice == "3":
                approve_delivery_agent()

            elif choice == "4":
                reject_delivery_agent()

            elif choice == "5":
                view_all_agents()

            elif choice == "6":
                book_shipment()

            elif choice == "7":
                assign_agent()

            elif choice == "8":
                track_shipment()

            elif choice == "9":
                update_shipment_status()

            elif choice == "10":
                show_attempt_history()

            elif choice == "11":
                show_reports()

            elif choice == "12":
                export_reports()

            elif choice == "0":
                break

            else:
                print("Invalid choice!")

        except ValueError as error:
            print("Input Error:", error)

        except Exception as error:
            print("Error:", error)

            
# MAIN MENU


def main():
    while True:
        print("\n================================")
        print(" SMART LOGISTICS MANAGEMENT")
        print("================================")

        print("1. Customer")
        print("2. Delivery Agent")
        print("3. Admin")
        print("0. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            customer_menu()

        elif choice == "2":
            delivery_agent_menu()

        elif choice == "3":
            admin_menu()

        elif choice == "0":
            print("Thank you for using Smart Logistics!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()

