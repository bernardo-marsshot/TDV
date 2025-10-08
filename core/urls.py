
from django.urls import path
from . import views

urlpatterns = [
    # API
    path("reservations/<str:code>/cost/", views.reservation_cost),
    path("clients/<int:client_id>/margin/", views.client_margin),

    # Templates
    path("reservations/", views.reservations_list_view, name="reservations_list"),
    path("reservations/<int:pk>/", views.reservation_detail_view, name="reservation_detail"),
    path("clients/<int:pk>/", views.client_margin_view, name="client_margin"),
]
