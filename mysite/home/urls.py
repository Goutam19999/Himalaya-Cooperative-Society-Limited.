from django.urls import path
from .views import emp_list, message_detail_view, team_view
from home import views

urlpatterns = [
    path('messages/<int:pk>/', message_detail_view, name='message_detail'),
    path('team/', team_view, name='team_page'),
    path('emp_list/', emp_list, name='emp_list'),
    path('notifications/',views.NotificationView.as_view(),name='notification'),
    path('news_activity/',views.NewsView.as_view(),name='news'),
    path('news/<slug:slug>/',views.news_detail, name='news_detail'),
    path('notificat/<int:pk>/', views.notification_detail, name='notification_detail'),
    path('program/<int:pk>/',views.ProgramOfferDetailView.as_view(), name='program_offer_detail'),
    path('service-take/<int:pk>/', views.service_take_detail, name='service_take_detail'),
    path('custom-search/', views.custom_search_view, name='custom_search'),
    path("exchange-rates/<str:currency_code>/", views.currency_detail, name="currency_detail"),
]