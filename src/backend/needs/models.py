from django.contrib.auth.models import User
from django.db import models


class AidNeed(models.Model):
    class Status(models.TextChoices):
        PENDING_REVIEW = 'pending_review', 'Pending Review'
        VERIFIED = 'verified', 'Verified'
        IN_PROGRESS = 'in_progress', 'In Progress'
        RESOLVED = 'resolved', 'Resolved'
        REJECTED = 'rejected', 'Rejected'

    class Category(models.TextChoices):
        WATER = 'water', 'Water'
        FOOD = 'food', 'Food'
        EDUCATION = 'education', 'Education'
        HEALTH = 'health', 'Health'
        CONSTRUCTION = 'construction', 'Construction'
        OTHER = 'other', 'Other'

    class Urgency(models.TextChoices):
        CRITICAL = 'critical', 'Critical'
        MEDIUM = 'medium', 'Medium'
        LOW = 'low', 'Low'

    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_needs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices)
    urgency = models.CharField(max_length=10, choices=Urgency.choices, default=Urgency.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING_REVIEW)
    latitude = models.FloatField()
    longitude = models.FloatField()
    evidence = models.FileField(upload_to='evidence/', blank=True, null=True)
    is_flagged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ModerationLog(models.Model):
    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    need = models.ForeignKey(AidNeed, on_delete=models.CASCADE, related_name='moderation_logs')
    moderator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='moderation_logs')
    decision = models.CharField(max_length=10, choices=Decision.choices)
    reason = models.TextField(blank=True)
    logged_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.decision} — {self.need.title}'


class Flag(models.Model):
    need = models.ForeignKey(AidNeed, on_delete=models.CASCADE, related_name='flags')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='flags')
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Flag on {self.need.title}'


class AidCommitment(models.Model):
    class Status(models.TextChoices):
        OFFERED = 'offered', 'Offered'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    need = models.ForeignKey(AidNeed, on_delete=models.CASCADE, related_name='commitments')
    volunteer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commitments')
    contributions = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    contact = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OFFERED)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.volunteer.username} → {self.need.title}'


class BlockedUser(models.Model):
    email_hash = models.CharField(max_length=64)
    phone_hash = models.CharField(max_length=64, blank=True)
    blocked_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='blocked_users'
    )
    blocked_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField()

    def __str__(self):
        return f'Blocked {self.email_hash[:8]}…'


class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    need = models.ForeignKey(
        AidNeed, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications'
    )
    message = models.CharField(max_length=500)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient.username}: {self.message[:40]}'
