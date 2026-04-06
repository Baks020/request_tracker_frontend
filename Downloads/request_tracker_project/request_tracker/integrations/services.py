from typing import Optional, Dict, Any
from django.conf import settings
from django.contrib.auth import get_user_model
import logging

from integrations.rt_client import RTClient

User = get_user_model()

logger = logging.getLogger("rt_service")


# =========================================================
# 👤 USER SERVICE
# =========================================================
class RTUserService:
    def __init__(self):
        self.client = RTClient()
        self.support_group_id = getattr(settings, "RT_SUPPORT_GROUP_ID", 1)

    def sync_user(self, user: User) -> None:
        """
        Sync Django user → RT using UserProfile
        """

        if not user.email:
            logger.warning("User %s has no email, skipping RT sync", user)
            return

        try:
            profile = user.userprofile

            # 🔍 Check if user exists in RT
            rt_user = self.client.find_user_by_email(user.email)

            payload = {
                "Name": user.username,
                "EmailAddress": user.email,
                "Privileged": profile.is_support,
            }

            # =====================================================
            # 🆕 CREATE USER
            # =====================================================
            if not rt_user:
                logger.info("Creating RT user for %s", user.email)

                response = self.client.create_user(payload)
                rt_id = response.get("id")

                if not rt_id:
                    raise ValueError("RT user creation failed (no ID returned)")

                # Save RT ID in profile
                profile.rt_user_id = rt_id
                profile.save(update_fields=["rt_user_id"])

                # Add to support group if needed
                if profile.is_support:
                    self._add_to_support_group(rt_id)

            # =====================================================
            # 🔄 UPDATE USER
            # =====================================================
            else:
                rt_id = rt_user.get("id")

                logger.info("Updating RT user %s (%s)", rt_id, user.email)

                self.client.update_user(rt_id, payload)

                # Ensure Django profile is synced
                if profile.rt_user_id != rt_id:
                    profile.rt_user_id = rt_id
                    profile.save(update_fields=["rt_user_id"])

                # Sync support role
                self._sync_support_role(profile, rt_id)

        except Exception as e:
            logger.error("Failed to sync user %s to RT: %s", user.email, str(e))
            raise

    def deactivate_user(self, user: User) -> None:
        """
        Disable RT user (do NOT delete)
        """
        profile = getattr(user, "userprofile", None)

        if not profile or not profile.rt_user_id:
            return

        try:
            logger.info("Disabling RT user %s", profile.rt_user_id)
            self.client.disable_user(profile.rt_user_id)

        except Exception as e:
            logger.error("Failed to disable RT user %s: %s", user.email, str(e))
            raise

    # =====================================================
    # 🔧 INTERNAL HELPERS
    # =====================================================
    def _add_to_support_group(self, rt_user_id: int) -> None:
        logger.info("Adding user %s to support group", rt_user_id)
        self.client.add_user_to_group(rt_user_id, self.support_group_id)

    def _remove_from_support_group(self, rt_user_id: int) -> None:
        logger.info("Removing user %s from support group", rt_user_id)
        self.client.remove_user_from_group(rt_user_id, self.support_group_id)

    def _sync_support_role(self, profile, rt_user_id: int) -> None:
        """
        Ensure RT group membership matches Django role
        """
        if profile.is_support:
            self._add_to_support_group(rt_user_id)
        else:
            self._remove_from_support_group(rt_user_id)


# =========================================================
# 🎫 TICKET SERVICE
# =========================================================
class RTTicketService:
    def __init__(self):
        self.client = RTClient()

    def create_ticket(
        self,
        user: User,
        subject: str,
        description: str,
        queue: str = "General",
    ) -> Dict[str, Any]:
        """
        Create ticket in RT using Django user
        """

        if not user.email:
            raise ValueError("User must have an email to create ticket")

        payload = {
            "Subject": subject,
            "Queue": queue,
            "Text": description,
            "Requestor": user.email,
        }

        try:
            logger.info("Creating ticket for %s", user.email)
            return self.client.create_ticket(payload)

        except Exception as e:
            logger.error("Failed to create ticket for %s: %s", user.email, str(e))
            raise

    def update_ticket(
        self,
        ticket_id: int,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            logger.info("Updating ticket %s", ticket_id)
            return self.client.update_ticket(ticket_id, payload)

        except Exception as e:
            logger.error("Failed to update ticket %s: %s", ticket_id, str(e))
            raise

    def reply_to_ticket(self, ticket_id: int, message: str) -> Dict[str, Any]:
        try:
            logger.info("Replying to ticket %s", ticket_id)
            return self.client.reply_to_ticket(ticket_id, message)

        except Exception as e:
            logger.error("Failed to reply to ticket %s: %s", ticket_id, str(e))
            raise

    def comment_on_ticket(self, ticket_id: int, message: str) -> Dict[str, Any]:
        try:
            logger.info("Commenting on ticket %s", ticket_id)
            return self.client.comment_on_ticket(ticket_id, message)

        except Exception as e:
            logger.error("Failed to comment on ticket %s: %s", ticket_id, str(e))
            raise

    def get_ticket(self, ticket_id: int) -> Dict[str, Any]:
        return self.client.get_ticket(ticket_id)

    def get_tickets(self, query: Optional[str] = None) -> Dict[str, Any]:
        return self.client.get_tickets(query=query)