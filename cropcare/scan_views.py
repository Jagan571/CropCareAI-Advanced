import logging

from django import forms
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from PIL import Image, UnidentifiedImageError

from .disease_kb import humanize_label
from .ml import predict_detailed
from .models import DiseaseScan

logger = logging.getLogger(__name__)

ALLOWED_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


class ScanForm(forms.ModelForm):
    class Meta:
        model = DiseaseScan
        fields = ["image"]
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"accept": "image/jpeg,image/png,image/webp", "class": "cc-file-input"}
            )
        }

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image:
            raise forms.ValidationError("Please choose a leaf image to upload.")
        if image.size > MAX_IMAGE_BYTES:
            raise forms.ValidationError("Image must be 5 MB or smaller.")
        if image.size == 0:
            raise forms.ValidationError("Uploaded file is empty.")
        try:
            image.seek(0)
            with Image.open(image) as im:
                fmt = (im.format or "").upper()
                im.verify()
            image.seek(0)
        except (UnidentifiedImageError, OSError, ValueError):
            raise forms.ValidationError("File is not a valid image. Choose a JPEG, PNG or WebP photo.")
        if fmt not in ALLOWED_FORMATS:
            raise forms.ValidationError("Choose a JPEG, PNG or WebP image.")
        return image


def _decorate_scans(scans):
    items = []
    for s in scans:
        info = humanize_label(s.disease_name)
        s.display_crop = info["crop"]
        s.display_disease = info["disease"]
        s.display_name = info["display_name"]
        s.is_healthy = info["healthy"]
        s.is_uncertain = s.confidence is not None and s.confidence < 60.0
        items.append(s)
    return items


@login_required(login_url="cropcare:login")
def scan_page(request):
    form = ScanForm(request.POST or None, request.FILES or None)
    prediction_error = False
    model_missing = False

    if request.method == "POST" and form.is_valid():
        scan = form.save(commit=False)
        scan.farmer = request.user
        scan.save()
        try:
            with scan.image.open("rb") as f:
                detailed = predict_detailed(f, top_k=3)
            if detailed is None:
                model_missing = True
            else:
                scan.disease_name = detailed["label"]
                scan.confidence = detailed["confidence"]
                scan.save(update_fields=["disease_name", "confidence"])
                request.session["last_scan_top_k"] = detailed["top_k"]
                return redirect("cropcare:disease_detail", pk=scan.pk)
        except Exception:
            logger.exception("Leaf prediction failed for scan %s", scan.pk)
            prediction_error = True

    scans = _decorate_scans(
        DiseaseScan.objects.filter(farmer=request.user).order_by("-created_at")
    )
    return render(
        request,
        "cropcare/scan.html",
        {
            "form": form if not (prediction_error or model_missing) else ScanForm(),
            "scans": scans,
            "prediction_error": prediction_error,
            "model_missing": model_missing,
        },
    )


@login_required(login_url="cropcare:login")
def scan_image(request, pk):
    scan = get_object_or_404(DiseaseScan, pk=pk, farmer=request.user)
    if not scan.image:
        raise Http404
    try:
        with scan.image.open("rb") as f:
            with Image.open(f) as im:
                fmt = (im.format or "").upper()
    except Exception:
        raise Http404
    content_type = ALLOWED_FORMATS.get(fmt, "application/octet-stream")
    response = FileResponse(scan.image.open("rb"), content_type=content_type)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


@login_required(login_url="cropcare:login")
@require_POST
def delete_scan(request, pk):
    scan = get_object_or_404(DiseaseScan, pk=pk, farmer=request.user)
    storage = scan.image.storage if scan.image else None
    name = scan.image.name if scan.image else None
    scan.delete()
    if storage and name:
        try:
            storage.delete(name)
        except Exception:
            logger.warning("Could not delete image file %s", name)
    return redirect("cropcare:scan")
