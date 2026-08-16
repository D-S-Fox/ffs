"""
06/08/2026 - Dylan Fox

This script will be used to query Google Calendar events and generate + email
it as a report. It's intent is to run once weekly to look for Bill and payday
events to send and estimate of what should be required to cover those upcoming bills.
"""

# TODO: Fix naming for spellcheck & allow all credentials to be set via ENV

# Built-in imports
import pathlib
import smtplib
from dataclasses import dataclass
from datetime import datetime, timedelta
from email.message import EmailMessage
from os.path import exists
from sys import exit as sexit
from sys import stderr
from zoneinfo import ZoneInfo

# Third-party/GoogleAPI imports
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

TEMPLATE = pathlib.Path(__file__).parent / "templates" / "bill_report.html"


@dataclass
class Bill:
    """Dataclass to contain variables for a bill"""

    name: str
    amount: float
    due_date: str


def send_email(message_construct: str, end_date: datetime) -> None:
    """Handles sending email from personal GMAIL account

    Args:
        message_construct:  Formatted string for Email body
        end_date:           Query end date (only used for print statement)
    """
    sender_email = "dylan2418@gmail.com"
    receiver_email = "thefoxhome22@gmail.com"
    formatted_end_date = str(end_date).split(" ", 1)[0]

    # Setup login credentials
    try:
        with open("gmail-AppPass.txt", encoding="utf-8") as gpass:
            app_password = gpass.readline()
    except FileNotFoundError as err:
        print(
            f"An error has occurred opening 'gmail-AppPass.txt'. Ensure it exists. {err}",
            file=stderr,
        )  # pylint: disable=line-too-long
        sexit(1)

    # Build the email message
    msg = EmailMessage()
    msg["Subject"] = f"{formatted_end_date} Bills Report"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content(message_construct, subtype="html")

    try:
        # Connect to Gmail's secure SMTP SSL server on port 465
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.send_message(msg)
        print("Email sent successfully!")
    except smtplib.SMTPException as e:
        print(f"An error occurred sending email: {e}", file=stderr)


def format_bill_email(
    start_date: datetime, end_date: datetime, bills: list[Bill]
) -> str:
    """Creates HTML formatted bills table for email body from HTML template

    Args
        start_date: Start range of query scope
        end_date:   End range of query scope
        bills:      List of Bill objects to be parsed

    Returns:
        HTML formatted email body of upcoming bills
    """
    rows = []
    total = 0

    for bill in bills:
        rows.append(f"""
        <tr>
            <td>{bill.due_date}</td>
            <td>{bill.name.split(" ", 1)[1]}</td>
            <td>${bill.amount:.2f}</td>
        </tr>
        """)

        total += bill.amount

    template = TEMPLATE.read_text()

    return template.format(
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d"),
        bill_rows="".join(rows),
        total=f"{total:.2f}",
    )


def query_weeks_events(
    creds: Credentials, cal_id: str, start_date: str, end_date: str
) -> list[Bill]:  # type: ignore
    """Queries weekly events and parses out events of interest.

    Args:
        creds:     Credentials object used to make API calls.
        cal_id:    String calendar ID to query
        start_date: Start range of query scope
        end_date:   End range of query scope

    Returns:
        A list of Bill objects to be constructed into email

    Raises:
        HttpError: Prints HTTP error information from googleapclient.errors
    """
    try:
        bills: list[Bill] = []
        service = build("calendar", "v3", credentials=creds)

        # Call the Calendar API
        # pylint: disable=no-member
        events_result = (
            service.events()
            .list(
                calendarId=cal_id,
                timeMin=start_date,
                timeMax=end_date,
                singleEvents=True,
                q="Bill:",
                orderBy="startTime",
                fields="items(summary,description,start)",
            )
            .execute()
        )
        events = events_result.get("items", [])

        if not events:
            print("No upcoming events found.")
            bill = Bill(name="None", amount=0.0, due_date="Never")
            bills.append(bill)
            return bills

        format_string: str = "%Y-%m-%d"
        for event in events:
            raw_date: str = event["start"].get("dateTime", event["start"].get("date"))
            convert_date: datetime = datetime.strptime(raw_date, format_string)
            formatted_date: str = convert_date.strftime("%a, %b %d")
            bill = Bill(
                name=event["summary"],
                amount=float(event["description"].replace("$", "")),
                due_date=formatted_date,
            )
            bills.append(bill)
        return bills

    except HttpError as error:
        print(f"An error occurred: {error}", file=stderr)
        sexit(1)


def request_new_token(scope: list, creds: Credentials) -> Credentials:
    """Uses credentials.json file to request new token for API calls and writes
    to new token.json file for reuse.

    Args:
        scope: list object for API scope permissions
        creds: current Credentials object from test_credentials function

    Raises:
        FileNotFoundError: if 'credentials.json' file not in CWD

    Returns:
        Credentials object which will be used for API calls.
    """

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        try:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", scope)
            creds = flow.run_local_server(port=0)  # type: ignore
        except FileNotFoundError:
            print(
                "The 'credentials.json' was not found. Generate and download an "
                "OAuth 2.0 Client ID JSON file with the required name using this link:\n"
                "https://console.cloud.google.com/apis/credentials?project=gcal-billtally",
                file=stderr,
            )
        else:
            with open("token.json", "w", encoding="utf-8") as token:
                token.write(creds.to_json())
    return creds


def test_credentials() -> Credentials:
    """Checks for current authenticated token requests new if needed.

    Calls:
        request_new_token: if token.json is not found or the credentials are not valid

    Returns:
        Credentials object which will be used for API calls.
    """

    scope = ["https://www.googleapis.com/auth/calendar.readonly"]

    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", scope)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        creds = request_new_token(scope, creds)
    return creds


def main():
    """Main"""
    calendar_id = "family00624031970710723642@group.calendar.google.com"

    num_weeks = 1
    now = datetime.now(ZoneInfo("America/Chicago"))
    start_date = now + timedelta(days=1)
    end_date = now + timedelta(weeks=num_weeks)

    creds = test_credentials()
    bills = query_weeks_events(
        creds, calendar_id, start_date.isoformat(), end_date.isoformat()
    )
    # msg = build_email_message(bills, start_date, end_date)
    msg = format_bill_email(start_date, end_date, bills)
    send_email(msg, end_date)


if __name__ == "__main__":
    main()
