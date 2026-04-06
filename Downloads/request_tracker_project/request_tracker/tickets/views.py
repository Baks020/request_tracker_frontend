# tickets/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from integrations.rt_client import RTClient
import requests
from django.contrib.auth.decorators import login_required
from integrations.services import RTTicketService


@login_required
def ticket_list(request):
    ticket_service = RTTicketService()

    try:
        all_tickets = ticket_service.get_tickets(query="id>0")
        tickets = []

        for t in all_tickets:
            # Owner could be dict or None
            owner_email = None
            owner = t.get("Owner")
            if isinstance(owner, dict):
                owner_email = owner.get("id")  # RT uses 'id' as username/email
            elif isinstance(owner, str):
                owner_email = owner

            # Requestor could be a list
            requestor_email = None
            requestor = t.get("Requestor")
            if isinstance(requestor, list) and len(requestor) > 0:
                requestor_email = requestor[0]  # take first email
            elif isinstance(requestor, str):
                requestor_email = requestor

            # Filter tickets
            if request.user.userprofile.is_support:
                # Support sees tickets assigned to them or unassigned
                if owner_email and owner_email != request.user.email:
                    continue
            else:
                # End users see tickets they requested
                if requestor_email != request.user.email:
                    continue

            tickets.append({
                "id": t.get("id"),
                "Subject": t.get("Subject"),
                "Priority": t.get("Priority", "medium"),
                "Status": t.get("Status"),
                "Queue": t.get("Queue", {}).get("id") if t.get("Queue") else None,
                "Owner": owner_email,
                "Requestor": requestor_email,
                "Created": t.get("Created"),
                "NumberOfComments": t.get("NumberOfComments", 0),
            })

    except Exception as e:
        print("Error fetching tickets:", e)
        tickets = []

    return render(request, "tickets/ticket_list.html", {"tickets": tickets})

def ticket_detail(request, pk):
    rt = RTClient()
    try:
        ticket = rt.get_ticket(pk)
        if not ticket:
            messages.error(request, "Ticket not found in RT.")
            return redirect("tickets:ticket_list")
    except requests.exceptions.RequestException as e:
        messages.error(request, f"Failed to fetch ticket from RT: {e}")
        return redirect("tickets:ticket_list")

    return render(request, "tickets/ticket_detail.html", {"ticket": ticket})


def ticket_create(request):
    if request.method == "POST":
        subject = request.POST.get("subject")
        description = request.POST.get("description")

        if not subject or not description:
            messages.error(request, "Subject and description are required.")
            return redirect("tickets:ticket_create")

        try:
            RTTicketService().create_ticket(
                user=request.user,  # ✅ request exists here
                subject=subject,
                description=description
            )
            messages.success(request, "Ticket created successfully.")
            return redirect("tickets:ticket_list")

        except Exception as e:
            messages.error(request, f"Failed to create ticket: {e}")
            return redirect("tickets:ticket_create")

    return render(request, "tickets/ticket_form.html")


def ticket_edit(request, pk):
    rt = RTClient()
    try:
        ticket = rt.get_ticket(pk)
        if not ticket:
            messages.error(request, "Ticket not found in RT.")
            return redirect("tickets:ticket_list")
    except requests.exceptions.RequestException as e:
        messages.error(request, f"Failed to fetch ticket from RT: {e}")
        return redirect("tickets:ticket_list")

    if request.method == "POST":
        subject = request.POST.get("subject")
        description = request.POST.get("description")
        if not subject or not description:
            messages.error(request, "Subject and description are required.")
            return redirect("tickets:ticket_edit", pk=pk)

        payload = {"Subject": subject, "Text": description}  # Use Text
        try:
            rt.update_ticket(pk, payload)
            messages.success(request, "Ticket updated successfully.")
            return redirect("tickets:ticket_detail", pk=pk)
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Failed to update ticket in RT: {e}")
            return redirect("tickets:ticket_edit", pk=pk)

    return render(request, "tickets/ticket_form.html", {"ticket": ticket})


def ticket_comment(request, pk):
    if request.method == "POST":
        content = request.POST.get("comment")
        if not content:
            messages.error(request, "Comment cannot be empty.")
            return redirect("tickets:ticket_detail", pk=pk)

        rt = RTClient()
        payload = {"Text": content}  # Use Text for comments
        try:
            rt.update_ticket(pk, payload)  # Reuse update_ticket
            messages.success(request, "Comment added successfully.")
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Failed to add comment in RT: {e}")

    return redirect("tickets:ticket_detail", pk=pk)


def ticket_update_status(request, pk):
    """Update the status of a ticket."""
    if request.method == "POST":
        status = request.POST.get("status")
        if not status:
            messages.error(request, "Status is required.")
            return redirect("tickets:ticket_detail", pk=pk)

        rt = RTClient()
        payload = {"Status": status}
        try:
            rt.update_ticket(pk, payload)
            messages.success(request, f"Ticket status updated to {status}.")
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Failed to update ticket status: {e}")

    return redirect("tickets:ticket_detail", pk=pk)


def comment_delete(request, pk, comment_pk):
    """
    Delete a comment from a ticket.
    Note: RT API might not support direct deletion; this is a placeholder.
    """
    messages.warning(request, "Deleting comments is not implemented in RTClient.")
    return redirect("tickets:ticket_detail", pk=pk)