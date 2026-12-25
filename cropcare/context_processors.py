"""Template context processor exposing authenticated user's profile and language."""

from .ai_service import LANGUAGES, LANG_META
from .models import Crop, FarmerProfile


def farmer_context(request):
    lang = request.session.get("cc_language", "")
    profile = None
    crops_count = 0
    display_name = ""
    initials = "F"
    auto_play_voice = False
    weather_alerts = True

    if getattr(request, "user", None) and request.user.is_authenticated:
        profile, _ = FarmerProfile.objects.get_or_create(user=request.user)
        if profile.language in LANGUAGES:
            lang = profile.language
        display_name = profile.display_name
        initials = profile.initials
        auto_play_voice = profile.auto_play_voice
        weather_alerts = profile.weather_alerts
        crops_count = Crop.objects.filter(farmer=request.user).count()

    if lang not in LANGUAGES:
        cookie_lang = request.COOKIES.get("cc_language", "")
        lang = cookie_lang if cookie_lang in LANGUAGES else "English"

    meta = LANG_META.get(lang, LANG_META["English"])
    return {
        "farmer_profile": profile,
        "user_display_name": display_name,
        "user_initials": initials,
        "user_crops_count": crops_count,
        "current_language": lang,
        "current_lang_iso": meta["iso"],
        "current_lang_bcp47": meta["bcp47"],
        "current_lang_short": meta["short"],
        "current_lang_native": meta["native"],
        "supported_languages": LANGUAGES,
        "auto_play_voice": auto_play_voice,
        "weather_alerts": weather_alerts,
    }
