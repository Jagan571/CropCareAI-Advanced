from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .weather_service import forecast, search_places

@login_required(login_url="cropcare:login")
@require_GET
def weather(request):
    try:
        query = request.GET.get("q", "").strip()
        if query:
            if len(query) < 2 or len(query) > 100:
                return JsonResponse({"error": "Invalid search"}, status=400)
            try:
                return JsonResponse({"places": search_places(query)})
            except Exception:
                return JsonResponse({"error": "Location search unavailable"}, status=503)
        lat, lon = float(request.GET["lat"]), float(request.GET["lon"])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError()
    except (KeyError, ValueError):
        return JsonResponse({"error": "Invalid location"}, status=400)
    try:
        return JsonResponse({"weather": forecast(lat, lon)})
    except Exception:
        return JsonResponse({"error": "Weather service unavailable"}, status=503)
