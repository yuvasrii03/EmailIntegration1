import json
import os
import time
from servicenow_client import is_incident_open, closeIncident


def check_and_close_ticket(parsed_data):
    # Load saved tickets from file
    if os.path.exists("tickets.json"):
        with open("tickets.json", "r") as f:
            open_tickets = json.load(f)
    else:
        open_tickets = {}

    alert_name = str(parsed_data)
    now = time.time()

    if alert_name in open_tickets:
        sys_id = open_tickets[alert_name]["sys_id"]
        minutes_passed = (now - open_tickets[alert_name]["time"]) / 60

        # Under 15 mins and still open -> return sys_id so processor updates it
        if minutes_passed < 15 and is_incident_open(sys_id):
            return sys_id

        # 15 mins or more passed -> close the old ticket
        if minutes_passed >= 15 and is_incident_open(sys_id):
            print("15 mins passed -> closing old incident...")
            closeIncident(sys_id)

    return None


def save_ticket(parsed_data, sys_id):
    if os.path.exists("tickets.json"):
        with open("tickets.json", "r") as f:
            open_tickets = json.load(f)
    else:
        open_tickets = {}

    alert_name = str(parsed_data)
    open_tickets[alert_name] = {"sys_id": sys_id, "time": time.time()}

    with open("tickets.json", "w") as f:
        json.dump(open_tickets, f, indent=2)
