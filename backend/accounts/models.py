from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    FREE = "FREE"
    PRO = "PRO"

    PLAN_CHOICES = [
        (FREE, "Free"),
        (PRO, "Pro"),
    ]

    profile_picture = models.ImageField(
        upload_to="profile_pictures/",
        blank=True,
        null=True
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    subscription_plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default=FREE
    )

    credits = models.PositiveIntegerField(default=10)

    total_videos = models.PositiveIntegerField(default=0)

    storage_used = models.BigIntegerField(default=0)

    is_email_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username