import json

from django import forms
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .ai_service import LANGUAGES, list_ollama_models, select_chat_model, select_local_translator_model
from .disease_kb import humanize_label
from .models import ChatConversation, Crop, DiseaseScan, FarmerProfile, Feedback

PAGES = {"language", "dashboard", "assistant", "disease", "crops", "tips", "history", "settings"}

CROP_IMAGES = {
    "Rice": "15d435bd8f26fb57.webp",
    "Tomato": "88857f198c34437b.webp",
    "Chilli": "564d28031b1f1330.webp",
    "Pulses": "b736f3c0d67ab4b3.webp",
    "Cotton": "9ea3a8e0c3c83a4b.webp",
    "Turmeric": "7f6a11a00f8e7767.webp",
    "Wheat": "0d5e60153ef591d6.webp",
}


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=False, label="Full name")
    email = forms.EmailField(required=False, label="Email address")

    class Meta(UserCreationForm.Meta):
        fields = ("username", "full_name", "email")

    def save(self, commit=True):
        user = super().save(commit=False)
        full_name = (self.cleaned_data.get("full_name") or "").strip()
        email = (self.cleaned_data.get("email") or "").strip()
        if full_name:
            parts = full_name.split(None, 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ""
        if email:
            user.email = email
        if commit:
            user.save()
            profile, _ = FarmerProfile.objects.get_or_create(user=user)
            if full_name:
                profile.full_name = full_name
                profile.save(update_fields=["full_name", "updated_at"])
        return user


def _pick_layout(request, name=""):
    layout = request.COOKIES.get("cropcare_layout")
    if layout not in ("mobile", "web"):
        ua = request.META.get("HTTP_USER_AGENT", "").lower()
        layout = "mobile" if "mobile" in ua else "web"
    if name == "tips":
        layout = "web"
    return layout


def _build_crops_context(user):
    crops = list(Crop.objects.filter(farmer=user).order_by("created_at"))
    for crop in crops:
        crop.image_url = static("cropcare/images/" + CROP_IMAGES.get(crop.crop_name, CROP_IMAGES["Rice"]))
    selected_names = {c.crop_name for c in crops}
    available_crops = [
        {"name": name, "image_url": static("cropcare/images/" + img), "selected": name in selected_names}
        for name, img in CROP_IMAGES.items()
    ]
    return {
        "saved_crops": crops,
        "crop_choices": list(CROP_IMAGES),
        "available_crops": available_crops,
    }


def _build_disease_context(user, scan=None, session=None):
    if scan is None:
        scan = (
            DiseaseScan.objects.filter(farmer=user)
            .exclude(disease_name="")
            .order_by("-created_at")
            .first()
        )
    if scan is None:
        return {"scan": None, "disease_info": None}

    info = humanize_label(scan.disease_name)
    is_uncertain = scan.confidence is not None and scan.confidence < 60.0
    top_k = []
    if session and session.get("last_scan_top_k"):
        raw_top = session.get("last_scan_top_k", [])
        if raw_top and raw_top[0].get("label") == scan.disease_name:
            top_k = [
                {
                    "display_name": humanize_label(item["label"])["display_name"],
                    "confidence": item["confidence"],
                }
                for item in raw_top
            ]
    return {
        "scan": scan,
        "disease_info": info,
        "scan_image_url": reverse("cropcare:scan_image", args=[scan.pk]),
        "is_uncertain": is_uncertain,
        "top_k": top_k,
    }


def _build_history_context(user):
    conversations = list(
        ChatConversation.objects.filter(farmer=user)
        .select_related("last_scan")
        .prefetch_related("messages")
        .order_by("-updated_at")[:50]
    )
    conv_items = []
    for c in conversations:
        msgs = list(c.messages.all())
        preview = ""
        for m in reversed(msgs):
            if m.content:
                preview = m.content[:140]
                break
        crop_tag = ""
        thumb_url = ""
        if c.last_scan_id and c.last_scan:
            info = humanize_label(c.last_scan.disease_name)
            crop_tag = info["crop"]
            thumb_url = reverse("cropcare:scan_image", args=[c.last_scan.pk])
        conv_items.append(
            {
                "id": c.pk,
                "title": c.title,
                "language": c.language,
                "preview": preview,
                "crop_tag": crop_tag,
                "thumb_url": thumb_url,
                "message_count": len(msgs),
                "updated_at": c.updated_at,
                "continue_url": f"{reverse('cropcare:assistant')}?conversation={c.pk}",
            }
        )

    scans = list(DiseaseScan.objects.filter(farmer=user).order_by("-created_at")[:20])
    scan_items = []
    for s in scans:
        info = humanize_label(s.disease_name)
        scan_items.append(
            {
                "id": s.pk,
                "display_name": info["display_name"],
                "crop": info["crop"],
                "disease": info["disease"],
                "confidence": round(s.confidence, 1) if s.confidence is not None else None,
                "is_healthy": info["healthy"],
                "is_uncertain": s.confidence is not None and s.confidence < 60.0,
                "created_at": s.created_at,
                "image_url": reverse("cropcare:scan_image", args=[s.pk]),
                "detail_url": reverse("cropcare:disease_detail", args=[s.pk]),
            }
        )
    return {"conversations": conv_items, "recent_scans": scan_items}


def page(request, name="language"):
    if name not in PAGES:
        raise Http404
    if name != "language" and not request.user.is_authenticated:
        return redirect(f"{reverse('cropcare:login')}?next={request.path}")

    layout = _pick_layout(request, name)
    template = "history" if layout == "mobile" and name == "settings" else name
    context = {}

    if name in ("crops", "dashboard"):
        context.update(_build_crops_context(request.user))

    if name == "dashboard":
        latest_scan = (
            DiseaseScan.objects.filter(farmer=request.user)
            .exclude(disease_name="")
            .order_by("-created_at")
            .first()
        )
        context["latest_scan_info"] = (
            {
                "id": latest_scan.pk,
                "display_name": humanize_label(latest_scan.disease_name)["display_name"],
                "confidence": round(latest_scan.confidence or 0, 1),
                "detail_url": reverse("cropcare:disease_detail", args=[latest_scan.pk]),
            }
            if latest_scan
            else None
        )
        context["scan_count"] = DiseaseScan.objects.filter(farmer=request.user).count()
        context["chat_count"] = ChatConversation.objects.filter(farmer=request.user).count()

    if name == "disease":
        context.update(_build_disease_context(request.user, session=request.session))

    if name in ("history", "settings"):
        context.update(_build_history_context(request.user))

    if name == "settings":
        installed = list_ollama_models()
        context["ollama_online"] = bool(installed)
        context["active_chat_model"] = select_chat_model(installed) if installed else ""
        context["active_translate_model"] = select_local_translator_model(installed) or ""
        context["recent_feedback"] = list(
            Feedback.objects.filter(farmer=request.user).order_by("-created_at")[:5]
        )

    if name == "tips":
        user_crop_names = list(
            Crop.objects.filter(farmer=request.user).values_list("crop_name", flat=True)
        )
        context["user_crop_names"] = user_crop_names

    return render(request, f"cropcare/{layout}_{template}.html", context)


@login_required(login_url="cropcare:login")
def disease_detail(request, pk):
    scan = get_object_or_404(DiseaseScan, pk=pk, farmer=request.user)
    layout = _pick_layout(request, "disease")
    context = _build_disease_context(request.user, scan=scan, session=request.session)
    return render(request, f"cropcare/{layout}_disease.html", context)


def login_page(request):
    if request.user.is_authenticated:
        return redirect("cropcare:dashboard")
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        profile, _ = FarmerProfile.objects.get_or_create(user=user)
        # Honor language selected on landing page only if user never explicitly set one
        if request.COOKIES.get("cc_language") in LANGUAGES and not profile.language:
            profile.language = request.COOKIES["cc_language"]
            profile.save(update_fields=["language", "updated_at"])
        request.session["cc_language"] = profile.language
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect("cropcare:dashboard")
    return render(request, "cropcare/auth.html", {"form": form, "register": False, "next": next_url})


def register_page(request):
    if request.user.is_authenticated:
        return redirect("cropcare:dashboard")
    form = RegisterForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        profile, _ = FarmerProfile.objects.get_or_create(user=user)
        chosen_lang = request.POST.get("language") or request.COOKIES.get("cc_language") or "English"
        if chosen_lang in LANGUAGES:
            profile.language = chosen_lang
            profile.save(update_fields=["language", "updated_at"])
        request.session["cc_language"] = profile.language
        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect("cropcare:dashboard")
    return render(request, "cropcare/auth.html", {"form": form, "register": True})


@require_POST
def logout_page(request):
    logout(request)
    return redirect("cropcare:language")


@login_required(login_url="cropcare:login")
@require_POST
def set_language(request):
    """Persist selected language to session, cookie, and authenticated user's FarmerProfile."""
    lang = ""
    if request.content_type and "application/json" in request.content_type:
        try:
            data = json.loads(request.body.decode("utf-8"))
            lang = data.get("language", "")
        except Exception:
            lang = ""
    else:
        lang = request.POST.get("language", "")

    if lang not in LANGUAGES:
        return JsonResponse({"error": "Unsupported language."}, status=400)

    request.session["cc_language"] = lang
    if request.user.is_authenticated:
        profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
        profile.language = lang
        profile.save(update_fields=["language", "updated_at"])

    resp = JsonResponse({"ok": True, "language": lang})
    resp.set_cookie("cc_language", lang, max_age=365 * 24 * 3600, samesite="Lax")
    return resp


@require_POST
def set_language_public(request):
    """Allow anonymous visitors on the language landing page to persist choice before login."""
    lang = ""
    if request.content_type and "application/json" in request.content_type:
        try:
            data = json.loads(request.body.decode("utf-8"))
            lang = data.get("language", "")
        except Exception:
            lang = ""
    else:
        lang = request.POST.get("language", "")

    if lang not in LANGUAGES:
        return JsonResponse({"error": "Unsupported language."}, status=400)

    request.session["cc_language"] = lang
    if request.user.is_authenticated:
        profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
        profile.language = lang
        profile.save(update_fields=["language", "updated_at"])

    resp = JsonResponse({"ok": True, "language": lang})
    resp.set_cookie("cc_language", lang, max_age=365 * 24 * 3600, samesite="Lax")
    return resp


@login_required(login_url="cropcare:login")
@require_POST
def update_profile(request):
    """Update only the currently authenticated user's profile and account details."""
    user = request.user
    profile, _ = FarmerProfile.objects.get_or_create(user=user)

    full_name = (request.POST.get("full_name") or "").strip()[:150]
    email = (request.POST.get("email") or "").strip()[:254]
    location = (request.POST.get("location") or "").strip()[:200]
    farm_size = (request.POST.get("farm_size") or "").strip()[:60]
    phone = (request.POST.get("phone") or "").strip()[:30]
    language = (request.POST.get("language") or profile.language).strip()

    if email:
        from django.core.validators import validate_email
        from django.core.exceptions import ValidationError
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Please enter a valid email address.")
            return redirect("cropcare:settings")

    if language not in LANGUAGES:
        language = profile.language or "English"

    # Update Django auth User fields safely
    if full_name:
        parts = full_name.split(None, 1)
        user.first_name = parts[0]
        user.last_name = parts[1] if len(parts) > 1 else ""
    else:
        user.first_name = ""
        user.last_name = ""
    user.email = email
    user.save(update_fields=["first_name", "last_name", "email"])

    # Update FarmerProfile fields
    profile.full_name = full_name
    profile.location = location
    profile.farm_size = farm_size
    profile.phone = phone
    profile.language = language
    if "preferences_present" in request.POST:
        profile.weather_alerts = request.POST.get("weather_alerts") == "on"
        profile.auto_play_voice = request.POST.get("auto_play_voice") == "on"
    profile.save()

    request.session["cc_language"] = language
    messages.success(request, "Profile updated successfully.")
    resp = redirect("cropcare:settings")
    resp.set_cookie("cc_language", language, max_age=365 * 24 * 3600, samesite="Lax")
    return resp


@login_required(login_url="cropcare:login")
@require_POST
def update_preferences(request):
    """Save notification & voice auto-play toggles for the authenticated user."""
    profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
    profile.weather_alerts = request.POST.get("weather_alerts") == "on"
    profile.auto_play_voice = request.POST.get("auto_play_voice") == "on"
    profile.save(update_fields=["weather_alerts", "auto_play_voice", "updated_at"])
    messages.success(request, "Preferences saved.")
    return redirect("cropcare:settings")


@login_required(login_url="cropcare:login")
@require_POST
def submit_feedback(request):
    """Persist farmer feedback in SQLite under the authenticated user."""
    text = (request.POST.get("feedback") or "").strip()[:2000]
    if not text:
        messages.error(request, "Please write your question or feedback before sending.")
        return redirect(f"{reverse('cropcare:settings')}#help-support")
    Feedback.objects.create(farmer=request.user, message=text)
    messages.success(request, "Thank you! Your feedback has been saved.")
    return redirect(f"{reverse('cropcare:settings')}#help-support")


@require_POST
def add_crop(request):
    if not request.user.is_authenticated:
        return redirect("cropcare:login")
    name = request.POST.get("crop_name", "")
    if name not in CROP_IMAGES:
        raise Http404
    Crop.objects.get_or_create(farmer=request.user, crop_name=name)
    return redirect("cropcare:crops")


@require_POST
def delete_crop(request, pk):
    if not request.user.is_authenticated:
        return redirect("cropcare:login")
    Crop.objects.filter(farmer=request.user, pk=pk).delete()
    return redirect("cropcare:crops")
