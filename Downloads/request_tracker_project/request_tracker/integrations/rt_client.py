import requests
from django.conf import settings
from typing import Any, Dict, Optional, List, Union
import logging

logger = logging.getLogger("rt_client")


class RTClient:
    def __init__(self) -> None:
        self.base: str = getattr(settings, "RT_BASE_URL", None)
        token: str = getattr(settings, "RT_API_TOKEN", None)

        if not self.base or not token:
            raise ValueError("RT_BASE_URL and RT_API_TOKEN must be set in settings/.env")

        self.base = self.base.rstrip("/")
        self.headers = {
            "Authorization": f"token {token}",
            "Content-Type": "application/json",
        }
        self.timeout = 10  # seconds

    # =========================================================
    # 🔧 INTERNAL REQUEST HANDLER
    # =========================================================
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base}{endpoint}"
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                timeout=self.timeout,
                **kwargs,
            )
            logger.info("%s %s -> %s", method, url, response.status_code)
            logger.debug("Response body: %s", response.text)

            response.raise_for_status()

            if response.text:
                return response.json()
            return {}

        except requests.Timeout:
            logger.error("RT request timeout: %s %s", method, url)
            raise

        except requests.RequestException as e:
            logger.error("RT request failed: %s %s | Error: %s", method, url, str(e))
            raise

    # =========================================================
    # 🎫 TICKETS
    # =========================================================
    def get_tickets(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return full ticket objects (not just IDs)."""
        params = {"query": query} if query else {}
        response = self._request("GET", "/tickets", params=params)
        items = response.get("items", [])
        full_tickets = []

        for item in items:
            ticket_id = item.get("id")
            if not ticket_id:
                continue
            full_ticket = self.get_ticket(ticket_id)
            if full_ticket:
                full_tickets.append(self.normalize_ticket(full_ticket))

        return full_tickets

    def get_ticket(self, ticket_id: int) -> Dict[str, Any]:
        data = self._request("GET", f"/ticket/{ticket_id}")
        return data

    def create_ticket(self, payload: Dict[str, Any], user: Optional[Any] = None) -> Dict[str, Any]:
        """Create ticket; ensures Requestor is always set."""
        if user:
            payload["Requestor"] = user.email
        payload.setdefault("Queue", "General")
        payload.setdefault("Status", "new")
        payload.setdefault("Priority", "0")
        return self._request("POST", "/ticket", json=payload)

    def update_ticket(self, ticket_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("PUT", f"/ticket/{ticket_id}", json=payload)

    # =========================================================
    # 👤 USERS
    # =========================================================
    def find_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        params = {"query": f"EmailAddress = '{email}'"}
        data = self._request("GET", "/users", params=params)
        items: List[Dict[str, Any]] = data.get("items", [])
        return items[0] if items else None

    def create_user(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/user", json=payload)

    def update_user(self, user_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("PUT", f"/user/{user_id}", json=payload)

    def disable_user(self, user_id: int) -> Dict[str, Any]:
        payload = {"Disabled": 1}
        return self._request("PUT", f"/user/{user_id}", json=payload)

    # =========================================================
    # 👥 GROUPS
    # =========================================================
    def add_user_to_group(self, user_id: int, group_id: int) -> Dict[str, Any]:
        payload = {"id": group_id, "Member": user_id}
        return self._request("POST", "/groupmember", json=payload)

    def remove_user_from_group(self, user_id: int, group_id: int) -> Dict[str, Any]:
        payload = {"id": group_id, "Member": user_id}
        return self._request("DELETE", "/groupmember", json=payload)

    # =========================================================
    # 💬 TICKET COMMENTS / REPLIES
    # =========================================================
    def reply_to_ticket(self, ticket_id: int, message: str) -> Dict[str, Any]:
        payload = {"Action": "correspond", "Text": message}
        return self._request("POST", f"/ticket/{ticket_id}/comment", json=payload)

    def comment_on_ticket(self, ticket_id: int, message: str) -> Dict[str, Any]:
        payload = {"Action": "comment", "Text": message}
        return self._request("POST", f"/ticket/{ticket_id}/comment", json=payload)

    # =========================================================
    # 🛠 HELPERS
    # =========================================================
    def normalize_ticket(self, ticket: Dict[str, Any]) -> Dict[str, Any]:
        """Return ticket in a uniform structure for template usage."""
        owner = ticket.get("Owner")
        if isinstance(owner, dict):
            owner_id = owner.get("id")
        else:
            owner_id = owner or None

        requestor = ticket.get("Requestor")
        if isinstance(requestor, list):
            requestor_email = requestor[0] if requestor else None
        else:
            requestor_email = requestor or None

        queue = ticket.get("Queue")
        if isinstance(queue, dict):
            queue_id = queue.get("id")
        else:
            queue_id = queue or None

        return {
            "id": ticket.get("id"),
            "Subject": ticket.get("Subject"),
            "Priority": ticket.get("Priority", "0"),
            "Status": ticket.get("Status", "new"),
            "Queue": queue_id,
            "Owner": owner_id,
            "Requestor": requestor_email,
            "Created": ticket.get("Created"),
            "NumberOfComments": ticket.get("NumberOfComments", 0),
        }