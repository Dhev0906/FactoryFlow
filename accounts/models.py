
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        SALESMAN = "SALESMAN", "Salesman"
        PRODUCTION = "PRODUCTION", "Production"
        AUDITOR = "AUDITOR", "Auditor"
        OWNER = "OWNER", "Owner"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.SALESMAN
    )

    def __str__(self):
        return f"{self.username} ({self.role})"
