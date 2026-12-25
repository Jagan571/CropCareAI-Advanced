import logging

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .ai_service import (
    LANGUAGES,
    generate_assistant_reply,
    list_ollama_models,
    select_chat_model,
    select_local_translator_model,
)
from .disease_kb import humanize_label
from .ml import predict_detailed
from .models import ChatConversation, ChatMessage, Crop, DiseaseScan, FarmerProfile

logger = logging.getLogger(__name__)


def _pick_layout(request):
    layout = request.COOKIES.get("cropcare_layout")
    if layout not in ("mobile", "web"):
        ua = request.META.get("HTTP_USER_AGENT", "").lower()
        layout = "mobile" if "mobile" in ua else "web"
    return layout


def _get_active_conversation(request, create=False):
    cid = request.GET.get("conversation") or request.POST.get("conversation_id") or request.session.get("active_conversation_id")
    conv = None
    if cid:
        try:
            conv = ChatConversation.objects.filter(pk=int(cid), farmer=request.user).first()
        except (TypeError, ValueError):
            conv = None
    if conv is None and create:
        profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
        conv = ChatConversation.objects.create(
            farmer=request.user,
            title="New Conversation",
            language=profile.language if profile.language in LANGUAGES else "English",
        )
    if conv is not None:
        request.session["active_conversation_id"] = conv.pk
    return conv


def _serialize_message(m):
    scan_data = None
    if m.scan_id and m.scan:
        info = humanize_label(m.scan.disease_name)
        scan_data = {
            "id": m.scan.pk,
            "crop": info["crop"],
            "disease": info["disease"],
            "display_name": info["display_name"],
            "confidence": round(m.scan.confidence, 1) if m.scan.confidence is not None else None,
            "is_healthy": info["healthy"],
            "is_uncertain": m.scan.confidence is not None and m.scan.confidence < 60.0,
            "image_url": reverse("cropcare:scan_image", args=[m.scan.pk]),
            "detail_url": reverse("cropcare:disease_detail", args=[m.scan.pk]),
        }
    return {
        "id": m.pk,
        "role": m.role,
        "content": m.content,
        "created_at": m.created_at.strftime("%b %d · %I:%M %p"),
        "language": m.language,
        "model_used": m.model_used,
        "scan": scan_data,
    }


@login_required(login_url="cropcare:login")
def assistant(request):
    profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
    if request.GET.get("new") == "1":
        request.session.pop("active_conversation_id", None)
        conv = None
        chat_messages = []
    else:
        conv = _get_active_conversation(request, create=False)
        if conv is None:
            conv = ChatConversation.objects.filter(farmer=request.user).order_by("-updated_at").first()
            if conv:
                request.session["active_conversation_id"] = conv.pk
        chat_messages = (
            [_serialize_message(m) for m in conv.messages.select_related("scan").all()]
            if conv
            else []
        )

    latest_scan = (
        DiseaseScan.objects.filter(farmer=request.user)
        .exclude(disease_name="")
        .order_by("-created_at")
        .first()
    )
    latest_scan_info = None
    if latest_scan:
        info = humanize_label(latest_scan.disease_name)
        latest_scan_info = {
            "id": latest_scan.pk,
            "display_name": info["display_name"],
            "crop": info["crop"],
            "disease": info["disease"],
            "confidence": round(latest_scan.confidence or 0, 1),
            "is_uncertain": (latest_scan.confidence or 0) < 60.0,
            "image_url": reverse("cropcare:scan_image", args=[latest_scan.pk]),
            "detail_url": reverse("cropcare:disease_detail", args=[latest_scan.pk]),
        }

    installed = list_ollama_models()
    layout = _pick_layout(request)
    template = f"cropcare/{layout}_assistant.html"
    return render(
        request,
        template,
        {
            "languages": LANGUAGES,
            "active_conversation": conv,
            "chat_messages": chat_messages,
            "latest_scan_info": latest_scan_info,
            "ollama_online": bool(installed),
            "active_chat_model": select_chat_model(installed) if installed else "",
            "active_translate_model": select_local_translator_model(installed) or "",
            "farmer_language": profile.language if profile.language in LANGUAGES else "English",
        },
    )


@login_required(login_url="cropcare:login")
@require_POST
def reply(request):
    profile, _ = FarmerProfile.objects.get_or_create(user=request.user)

    if request.POST.get("reset") == "1":
        request.session.pop("active_conversation_id", None)
        request.session["chat_history"] = []
        return JsonResponse({"ok": True, "conversation_id": None})

    language = request.POST.get("language", profile.language or "English")
    if language not in LANGUAGES:
        language = "English"

    # Keep user's language preference in sync
    if profile.language != language:
        profile.language = language
        profile.save(update_fields=["language", "updated_at"])
    request.session["cc_language"] = language

    message = request.POST.get("message", "").strip()[:2000]
    image = request.FILES.get("image")

    if not message and not image:
        return JsonResponse({"error": "Enter a question or attach a leaf photo."}, status=400)

    conv = _get_active_conversation(request, create=True)
    conv.language = language

    scan = None
    scan_label = ""
    scan_confidence = None
    scan_payload = None
    top_k = []

    if image:
        from .scan_views import ScanForm

        form = ScanForm({}, {"image": image})
        if not form.is_valid():
            err = form.errors.get("image", ["Invalid image. Use JPEG, PNG or WebP under 5 MB."])[0]
            return JsonResponse({"error": str(err)}, status=400)

        scan = form.save(commit=False)
        scan.farmer = request.user
        scan.save()

        try:
            with scan.image.open("rb") as f:
                detailed = predict_detailed(f, top_k=3)
            if detailed:
                scan.disease_name = detailed["label"]
                scan.confidence = detailed["confidence"]
                scan.save(update_fields=["disease_name", "confidence"])
                scan_label = scan.disease_name
                scan_confidence = scan.confidence
                top_k = detailed["top_k"]
                request.session["last_scan_top_k"] = top_k
                conv.last_scan = scan
                info = humanize_label(scan_label)
                scan_payload = {
                    "id": scan.pk,
                    "raw_label": scan_label,
                    "crop": info["crop"],
                    "disease": info["disease"],
                    "display_name": info["display_name"],
                    "confidence": round(scan_confidence, 1),
                    "is_healthy": info["healthy"],
                    "is_uncertain": detailed["is_uncertain"],
                    "image_url": reverse("cropcare:scan_image", args=[scan.pk]),
                    "detail_url": reverse("cropcare:disease_detail", args=[scan.pk]),
                    "top_k": [
                        {
                            "label": humanize_label(t["label"])["display_name"],
                            "confidence": t["confidence"],
                        }
                        for t in top_k
                    ],
                }
            else:
                return JsonResponse(
                    {"error": "Image saved, but the local disease model file is missing."},
                    status=503,
                )
        except Exception:
            logger.exception("Prediction failed for uploaded scan %s", scan.pk)
            return JsonResponse(
                {"error": "Image saved, but disease prediction failed. Please try a clearer photo."},
                status=500,
            )
    else:
        # Use active conversation's last scan, or user's latest scan, for context
        context_scan = conv.last_scan
        if context_scan is None:
            context_scan = (
                DiseaseScan.objects.filter(farmer=request.user)
                .exclude(disease_name="")
                .order_by("-created_at")
                .first()
            )
        if context_scan and context_scan.disease_name:
            scan_label = context_scan.disease_name
            scan_confidence = context_scan.confidence

    # Build English conversation history from DB (strictly scoped to this user's conversation)
    recent_msgs = list(conv.messages.order_by("-created_at")[:6])
    recent_msgs.reverse()
    history_en = [
        {"role": m.role, "content": (m.english_content or m.content)[:700]}
        for m in recent_msgs
    ]

    farmer_crops = list(Crop.objects.filter(farmer=request.user).values_list("crop_name", flat=True))

    ai_result = generate_assistant_reply(
        message=message,
        language=language,
        history_en=history_en,
        scan_label=scan_label,
        scan_confidence=scan_confidence,
        has_new_image=bool(scan),
        farmer_name=profile.display_name,
        farmer_crops=farmer_crops,
    )

    # Save conversation title from first meaningful message or scan
    if conv.title == "New Conversation":
        if scan_payload:
            conv.title = scan_payload["display_name"][:120]
        elif message:
            conv.title = message[:80]
    conv.save(update_fields=["title", "language", "last_scan", "updated_at"])

    # Persist both user & assistant messages to SQLite
    user_display_text = message or (
        f"Uploaded leaf photo for scanning" if scan else "Explain my latest scan."
    )
    ChatMessage.objects.create(
        conversation=conv,
        role="user",
        content=user_display_text,
        english_content=ai_result["query_en"],
        scan=scan,
        language=language,
    )
    bot_msg = ChatMessage.objects.create(
        conversation=conv,
        role="assistant",
        content=ai_result["answer"],
        english_content=ai_result["answer_en"],
        scan=scan,
        language=language,
        model_used=ai_result["model"],
    )

    return JsonResponse(
        {
            "answer": ai_result["answer"],
            "conversation_id": conv.pk,
            "message_id": bot_msg.pk,
            "language": language,
            "scan": scan_payload,
            "active_context": humanize_label(scan_label)["display_name"] if scan_label else "",
            "model": ai_result["model"],
            "used_ollama": ai_result["used_ollama"],
            "translation_backend": ai_result["translation_backend"],
            "elapsed_seconds": ai_result["elapsed_seconds"],
            "warning": ai_result["warning"],
            "created_at": bot_msg.created_at.strftime("%b %d · %I:%M %p"),
        }
    )


@login_required(login_url="cropcare:login")
@require_POST
def delete_conversation(request, pk):
    conv = get_object_or_404(ChatConversation, pk=pk, farmer=request.user)
    if request.session.get("active_conversation_id") == conv.pk:
        request.session.pop("active_conversation_id", None)
    conv.delete()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True})
    from django.shortcuts import redirect
    return redirect("cropcare:history")


@login_required(login_url="cropcare:login")
def ai_status(request):
    """Lightweight health check endpoint for UI status indicator."""
    installed = list_ollama_models(force_refresh=request.GET.get("refresh") == "1")
    return JsonResponse(
        {
            "ollama_online": bool(installed),
            "installed_models": installed,
            "chat_model": select_chat_model(installed) if installed else None,
            "translate_model": select_local_translator_model(installed),
        }
    )
