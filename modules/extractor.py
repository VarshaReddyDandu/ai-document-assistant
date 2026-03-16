import re

def extract_fields(text):

    fields = {}

    receipt = re.search(r"[A-Z]{3}[0-9]{10}", text)
    if receipt:
        fields["Receipt Number"] = receipt.group()

    notice_date = re.search(r"NOTICE DATE[:\s]*([0-9/]+)", text, re.IGNORECASE)
    if notice_date:
        fields["Notice Date"] = notice_date.group(1)

    appointment = re.search(r"APPOINTMENT DATE[:\s]*([0-9/]+)", text, re.IGNORECASE)
    if appointment:
        fields["Appointment Date"] = appointment.group(1)

    return fields