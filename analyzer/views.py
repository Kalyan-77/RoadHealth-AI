import os
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import RoadImage
from .forms import RoadImageForm
from django.conf import settings
import cv2
import numpy as np

HF_API_TOKEN = ""  # Replace with your HuggingFace token
HF_MODEL = ""       # Pre-trained pothole model


# =====================================================
# HUGGING FACE DAMAGE DETECTION (AI MODEL)
# =====================================================
def detect_with_huggingface(image_path):
    """
    Uses Hugging Face’s inference API to detect potholes or road damages.
    """
    try:
        API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"
        headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}

        with open(image_path, "rb") as f:
            data = f.read()

        response = requests.post(API_URL, headers=headers, data=data)
        if response.status_code == 200:
            detections = response.json()
            damage_objects = []
            for det in detections:
                if det.get('score', 0) > 0.3:
                    damage_objects.append({
                        'label': det.get('label', 'damage'),
                        'score': det.get('score', 0)
                    })
            return {
                'detections': damage_objects,
                'count': len(damage_objects)
            }
    except Exception as e:
        print(f"[HuggingFace API Error] {e}")
    return None


# =====================================================
# LOCAL ENHANCED OPENCV DAMAGE ANALYSIS
# =====================================================
def enhanced_pothole_detection(image_path):
    """
    Advanced OpenCV detection method for potholes and cracks.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        total_pixels = height * width

        # Denoise while preserving edges
        bilateral = cv2.bilateralFilter(gray, 9, 75, 75)

        # Detect dark regions (potholes)
        _, dark_thresh = cv2.threshold(bilateral, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        dark_thresh = cv2.morphologyEx(dark_thresh, cv2.MORPH_CLOSE, kernel)
        dark_thresh = cv2.morphologyEx(dark_thresh, cv2.MORPH_OPEN, kernel)
        contours, _ = cv2.findContours(dark_thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        potholes = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            min_area = total_pixels * 0.0005
            max_area = total_pixels * 0.15
            if min_area < area < max_area:
                perimeter = cv2.arcLength(cnt, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    if 0.2 < circularity < 0.95:
                        potholes.append({'area': area, 'circularity': circularity})

        # Crack detection
        edges = cv2.Canny(bilateral, 50, 150)
        kernel_line = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        dilated = cv2.dilate(edges, kernel_line, iterations=1)
        crack_contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        cracks = []
        for cnt in crack_contours:
            area = cv2.contourArea(cnt)
            if area > 100:
                x, y, w, h = cv2.boundingRect(cnt)
                aspect_ratio = float(max(w, h)) / float(min(w, h) + 1)
                if aspect_ratio > 5 and area < 5000:
                    cracks.append({'length': max(w, h), 'area': area})

        # Texture & edge analysis
        texture_score = cv2.Laplacian(bilateral, cv2.CV_64F).var()
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        color_std = np.std(hsv[:, :, 2])
        edge_density = (np.sum(edges > 0) / total_pixels) * 100

        return {
            'potholes': len(potholes),
            'pothole_total_area': sum(p['area'] for p in potholes),
            'cracks': len(cracks),
            'crack_total_length': sum(c['length'] for c in cracks),
            'texture_variance': round(texture_score, 2),
            'color_variance': round(color_std, 2),
            'edge_density': round(edge_density, 2),
            'image_area': total_pixels
        }
    except Exception as e:
        print(f"[OpenCV Detection Error] {e}")
        return None


# =====================================================
# COMBINE RESULTS INTO SEVERITY REPORT
# =====================================================
def calculate_accurate_severity(opencv_results, api_results=None):
    """
    Combine both OpenCV + AI detections into a human-readable severity report.
    """
    if not opencv_results:
        return {
            "severity": "Unknown",
            "emoji": "❓",
            "score": 0,
            "confidence": "Low",
            "action": "Unable to analyze",
            "details": ["Analysis failed"]
        }

    severity_score = 0
    details = []

    # --- POTHOLE SCORE ---
    potholes = opencv_results.get('potholes', 0)
    pothole_area = opencv_results.get('pothole_total_area', 0)
    total_area = opencv_results.get('image_area', 1)
    pothole_percentage = (pothole_area / total_area) * 100

    if potholes > 0:
        details.append(f"{potholes} pothole(s) covering {pothole_percentage:.2f}% area")
        if potholes >= 5 or pothole_percentage > 8:
            severity_score += 6
        elif potholes >= 3 or pothole_percentage > 4:
            severity_score += 4.5
        elif potholes >= 1 or pothole_percentage > 1:
            severity_score += 3

    # --- CRACK SCORE ---
    cracks = opencv_results.get('cracks', 0)
    if cracks > 0:
        details.append(f"{cracks} crack(s) detected")
        if cracks >= 15:
            severity_score += 3
        elif cracks >= 8:
            severity_score += 2
        elif cracks >= 3:
            severity_score += 1

    # --- SURFACE ROUGHNESS ---
    texture = opencv_results.get('texture_variance', 0)
    edge_density = opencv_results.get('edge_density', 0)
    if texture > 500 and edge_density > 25:
        severity_score += 1
        details.append(f"Rough surface detected (texture: {texture:.0f})")

    # --- API (AI MODEL) ---
    if api_results and api_results.get('count', 0) > 0:
        ai_count = api_results['count']
        details.append(f"AI model detected {ai_count} damage object(s)")
        severity_score += min(ai_count * 0.5, 2)

    # --- FINAL SEVERITY LEVEL ---
    if severity_score >= 6.5:
        severity = "Severe"; emoji = "🚨"; action = "Immediate repair required"
    elif severity_score >= 4.0:
        severity = "Moderate"; emoji = "⚠️"; action = "Schedule repairs soon"
    elif severity_score >= 2.5:
        severity = "Minor"; emoji = "⚡"; action = "Monitor and maintain"
    else:
        severity = "Good"; emoji = "✅"; action = "No repair needed"

    return {
        "severity": severity,
        "emoji": emoji,
        "score": round(severity_score, 2),
        "confidence": "High" if severity_score > 2 else "Medium",
        "action": action,
        "details": details
    }


# =====================================================
# DJANGO VIEWS
# =====================================================
@login_required
def upload_road_image(request):
    """
    Handle user uploads + analyze the image immediately after upload.
    """
    if request.method == 'POST':
        form = RoadImageForm(request.POST, request.FILES)
        if form.is_valid():
            road_image = form.save(commit=False)
            road_image.user = request.user
            road_image.uploaded_at = timezone.now()
            road_image.save()

            img_path = road_image.image.path

            # Run local + API analysis
            opencv_results = enhanced_pothole_detection(img_path)
            api_results = detect_with_huggingface(img_path)
            assessment = calculate_accurate_severity(opencv_results, api_results)

            # Format result
            result_text = (
                f"{assessment['severity']} Road Condition {assessment['emoji']}\n"
                f"Score: {assessment['score']}/10\n"
                f"Confidence: {assessment['confidence']}\n"
                f"Action: {assessment['action']}\n\n"
                f"Details:\n" + "\n".join(f"• {d}" for d in assessment['details'])
            )

            road_image.result = result_text
            road_image.analyzed = True
            road_image.save()
            return redirect('analysis_result', pk=road_image.id)
    else:
        form = RoadImageForm()
    return render(request, 'upload.html', {'form': form})


@login_required
def analysis_result(request, pk):
    """
    Show analysis result for the uploaded road image.
    """
    road_image = get_object_or_404(RoadImage, id=pk, user=request.user)
    return render(request, 'result.html', {'road_image': road_image})


@login_required
def user_reports(request):
    """
    Show all uploaded reports for the current user.
    """
    reports = RoadImage.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'reports.html', {'reports': reports})
