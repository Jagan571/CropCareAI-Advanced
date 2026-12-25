from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


LANGUAGE_CHOICES = [
    ("English", "English"),
    ("Telugu", "Telugu"),
    ("Hindi", "Hindi"),
    ("Tamil", "Tamil"),
    ("Kannada", "Kannada"),
]


class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="farmer_profile")
    full_name = models.CharField(max_length=150, blank=True)
    location = models.CharField(max_length=200, blank=True)
    farm_size = models.CharField(max_length=60, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    language = models.CharField(max_length=30, default="English", choices=LANGUAGE_CHOICES)
    weather_alerts = models.BooleanField(default=True)
    auto_play_voice = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def display_name(self):
        if self.full_name and self.full_name.strip():
            return self.full_name.strip()
        user_full = f"{self.user.first_name} {self.user.last_name}".strip()
        return user_full or self.user.username

    @property
    def initials(self):
        parts = [p for p in self.display_name.split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return (self.display_name[:2] or "F").upper()

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def ensure_farmer_profile(sender, instance, created, **kwargs):
    if created:
        FarmerProfile.objects.get_or_create(user=instance)


class Crop(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE)
    crop_name = models.CharField(max_length=100)
    variety = models.CharField(max_length=100, blank=True)
    area = models.FloatField(default=0)
    planting_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.crop_name


class DiseaseScan(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="disease_scans")
    image = models.ImageField(upload_to="disease_scans/%Y/%m/%d/")
    created_at = models.DateTimeField(auto_now_add=True)
    disease_name = models.CharField(max_length=150, blank=True)
    confidence = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.farmer.username} - {self.created_at}"


class ChatConversation(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chat_conversations")
    title = models.CharField(max_length=200, default="New Conversation")
    language = models.CharField(max_length=30, default="English", choices=LANGUAGE_CHOICES)
    last_scan = models.ForeignKey(
        DiseaseScan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conversations",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.farmer.username}: {self.title}"


class ChatMessage(models.Model):
    ROLE_CHOICES = [("user", "User"), ("assistant", "Assistant")]
    conversation = models.ForeignKey(
        ChatConversation, on_delete=models.CASCADE, related_name="messages"
    )
    role = models.CharField(max_length=12, choices=ROLE_CHOICES)
    content = models.TextField()
    english_content = models.TextField(blank=True)
    scan = models.ForeignKey(
        DiseaseScan, on_delete=models.SET_NULL, null=True, blank=True, related_name="chat_messages"
    )
    language = models.CharField(max_length=30, default="English")
    model_used = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.conversation_id} [{self.role}]"


class Feedback(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="feedbacks")
    message = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Feedback by {self.farmer.username} ({self.created_at:%Y-%m-%d})"
