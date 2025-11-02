from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_road_image, name='upload_road_image'),
    path('result/<int:pk>/', views.analysis_result, name='analysis_result'),
    path('reports/', views.user_reports, name='user_reports'),
]
