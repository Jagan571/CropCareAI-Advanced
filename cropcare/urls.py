from django.urls import path
from . import views, scan_views, assistant_views, weather_views

app_name = 'cropcare'

urlpatterns = [
    path('', views.page, name='language'),
    path('api/weather/', weather_views.weather, name='weather'),
    path('api/language/', views.set_language_public, name='set_language'),
    path('api/ai-status/', assistant_views.ai_status, name='ai_status'),
    path('assistant/', assistant_views.assistant, name='assistant'),
    path('assistant/reply/', assistant_views.reply, name='assistant_reply'),
    path('assistant/conversation/<int:pk>/delete/', assistant_views.delete_conversation, name='delete_conversation'),
    path('scan/', scan_views.scan_page, name='scan'),
    path('scan/<int:pk>/image/', scan_views.scan_image, name='scan_image'),
    path('scan/<int:pk>/delete/', scan_views.delete_scan, name='delete_scan'),
    path('disease/<int:pk>/', views.disease_detail, name='disease_detail'),
    path('settings/profile/', views.update_profile, name='update_profile'),
    path('settings/preferences/', views.update_preferences, name='update_preferences'),
    path('settings/feedback/', views.submit_feedback, name='submit_feedback'),
    path('crops/add/', views.add_crop, name='add_crop'),
    path('crops/<int:pk>/delete/', views.delete_crop, name='delete_crop'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('logout/', views.logout_page, name='logout'),
    *[
        path(f'{name}/', views.page, {'name': name}, name=name)
        for name in ['dashboard', 'disease', 'crops', 'tips', 'history', 'settings']
    ],
]
