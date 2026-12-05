import os
import json
import requests
from json2html import json2html

URL = "https://dev506264.service-now.com"
USER = "admin"
PASSWORD = "7fnMSpcDD$@1"


def createIncidents(data, attachment, filepath=None):
    api_url = f"{URL}/api/now/table/incident"
    html_data = json2html.convert(json=data)

    payload = {
        "short_description": f"Server Alert: {json.dumps(data)}",
        "description": "Server status",
        "work_notes": f"[code]{html_data}[/code]",
        "urgency": 1,
        "impact": 1
    }

    response = requests.post(api_url, auth=(USER, PASSWORD), json=payload, timeout=30)

    if response.status_code in (200, 201):
        result = response.json()["result"]
        ticket_id = result["number"]
        sys_id = result["sys_id"]
        print(f"Created Incident: {ticket_id}")

        if attachment and filepath and os.path.exists(filepath):
            upload_file(sys_id, filepath)

        return sys_id

    print(f"Failed to create incident: {response.status_code}")
    return None


def upload_file(sys_id, filepath):
    upload_url = f"{URL}/api/now/attachment/upload"
    with open(filepath, "rb") as f:
        requests.post(
            upload_url,
            auth=(USER, PASSWORD),
            data={"table_name": "incident", "table_sys_id": sys_id},
            files={"uploadFile": (os.path.basename(filepath), f)},
            timeout=30
        )
    print(f"Attached file: {os.path.basename(filepath)}")


def is_incident_open(sys_id):
    api_url = f"{URL}/api/now/table/incident/{sys_id}"
    response = requests.get(api_url, auth=(USER, PASSWORD), timeout=30)

    if response.status_code == 200:
        state = str(response.json()["result"].get("state", ""))
        return state not in ("6", "7")  # 6 = Resolved, 7 = Closed

    return False


def updateIncident(sys_id, data, attachment=False, filepath=None):
    api_url = f"{URL}/api/now/table/incident/{sys_id}"
    payload = {
        "work_notes": f"Duplicate alert received:\n{json.dumps(data, indent=2)}"
    }

    response = requests.patch(api_url, auth=(USER, PASSWORD), json=payload, timeout=30)
    if response.status_code == 200:
        print(f"Updated existing incident: {sys_id}")
        if attachment and filepath and os.path.exists(filepath):
            upload_file(sys_id, filepath)


def closeIncident(sys_id):
    api_url = f"{URL}/api/now/table/incident/{sys_id}"
    payload = {
        "caller_id": "System Administrator",
        "assigned_to": "admin",
        "close_code": "Resolved- Fixed by Caller",
        "close_notes": "closed after 15 minutes",
        "state": 6
    }

    response = requests.patch(api_url, auth=(USER, PASSWORD), json=payload, timeout=30)
    if response.status_code == 200:
        print(f"Closed incident: {sys_id}")
