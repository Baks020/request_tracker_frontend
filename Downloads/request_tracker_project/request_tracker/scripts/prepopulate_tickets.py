#!/usr/bin/env python
"""
Pre-populate sample RT tickets using RTTicketService.
This script uses root token to create tickets for different end-users
and assign them to support users for testing purposes.
"""
import sys
import os
import django
from django.utils import timezone

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "request_tracker.settings.dev")
import django
django.setup()

from django.contrib.auth import get_user_model
from integrations.services import RTTicketService

User = get_user_model()
ticket_service = RTTicketService()

# Define sample users and tickets
end_users = [
    {"email": "alice@example.com", "subject": "Cannot login", "description": "Login fails with error 403."},
    {"email": "bob@example.com", "subject": "Billing issue", "description": "Payment not reflecting in account."},
    {"email": "carol@example.com", "subject": "Feature request", "description": "Add dark mode to dashboard."},
]

support_users = [
    {"email": "support@example.com"},
    {"email": "support@example.com"},
]

# Create tickets
for i, user in enumerate(end_users):
    # Alternate assignment to support users
    owner_email = support_users[i % len(support_users)]["email"]
    
    payload = {
        "Subject": user["subject"],
        "Queue": "General",
        "Text": user["description"],
        "Requestor": user["email"],
        "Owner": owner_email,
    }

    try:
        ticket = ticket_service.client.create_ticket(payload)
        print(f"✅ Created ticket #{ticket.get('id')} for {user['email']} assigned to {owner_email}")
    except Exception as e:
        print(f"❌ Failed to create ticket for {user['email']}: {e}")

print("✅ Pre-population complete.")