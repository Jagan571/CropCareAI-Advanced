from django.contrib import admin
from .models import FarmerProfile, Crop, DiseaseScan, ChatConversation, ChatMessage, Feedback


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "location", "farm_size", "language", "updated_at")
    search_fields = ("user__username", "user__email", "full_name", "location")


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ("crop_name", "farmer", "variety", "area", "created_at")
    list_filter = ("crop_name",)


@admin.register(DiseaseScan)
class DiseaseScanAdmin(admin.ModelAdmin):
    list_display = ("farmer", "disease_name", "confidence", "created_at")
    list_filter = ("disease_name",)


@admin.register(ChatConversation)
class ChatConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "farmer", "language", "updated_at")
    list_filter = ("language",)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("conversation", "role", "language", "model_used", "created_at")
    list_filter = ("role", "language")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("farmer", "created_at")
    search_fields = ("farmer__username", "message")
