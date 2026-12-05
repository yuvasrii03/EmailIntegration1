from gmail_fetcher import fetch_unread_emails
from processor import process_file

if __name__ == "__main__":
    gmail_token = ""
    unread_emails = fetch_unread_emails(gmail_token, limit=5)

    for email in unread_emails:
        print(f"\n--- Processing Email: {email['subject']} ---")
        if email["files"]:
            for attached_path in email["files"]:
                process_file(filepath=attached_path)
        elif email["body"]:
            process_file(content=email["body"])


