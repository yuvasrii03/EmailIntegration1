from Mailparser import parse_html_table, parse_html_template, parse_textfile
from email_sender import send_mail
from servicenow_client import createIncidents, updateIncident
from correlator import check_and_close_ticket, save_ticket

# 5. Main Router: Inspect content and call the right parser
def process_file(content=None, filepath=None):
    if not content and filepath:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

    lower_content = content.lower()

    # Check if file contains HTML tags
    if "<html" in lower_content or "<body" in lower_content or "<table" in lower_content:
        # Check if it has a proper table with headers (<th>)
        if "<table" in lower_content and "<th" in lower_content:
            print("Detected HTML Table -> calling parse_html_table")
            parsed_data = parse_html_table(content)
            attachment = False
            contenttype = "tableformat"
        else:
            print("Detected HTML without table headers -> calling parse_html_template")
            parsed_data, filepath = parse_html_template(content)
            attachment = True
            contenttype = "text"


    elif "<br" in lower_content:
        print("Detected HTML without table headers -> calling parse_html_template")
        parsed_data, filepath = parse_html_template(content)
        attachment = True
        contenttype = "text"
    else:
        print("Detected Plain Text -> calling parse_textfile")
        parsed_data = parse_textfile(content.splitlines())
        attachment=False
        contenttype="tableformat"

    # Step 2: Check if duplicate (or close if >= 15 mins old)
    existing_sys_id = check_and_close_ticket(parsed_data)

    if existing_sys_id:
        print("Duplicate alert -> updating same incident...")
        updateIncident(existing_sys_id, parsed_data, attachment, filepath)
    else:
        print("New alert -> sending email and creating incident...")
        send_mail(parsed_data, attachment, contenttype, filepath)
        sys_id = createIncidents(parsed_data, attachment, filepath)
        if sys_id:
            save_ticket(parsed_data, sys_id)
