from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    # 🔗 RT linkage
    rt_user_id = models.IntegerField(null=True, blank=True)

    # 👥 Role mapping
    is_support = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username