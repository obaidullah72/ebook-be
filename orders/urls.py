from django.urls import path
from .views import OrderListCreateView, OrderDetailView, MyOrdersView, MyDownloadsView

urlpatterns = [
    path("orders/", OrderListCreateView.as_view(), name="order-list-create"),
    path("orders/my/", MyOrdersView.as_view(), name="my-orders"),
    path("orders/downloads/my/", MyDownloadsView.as_view(), name="my-downloads"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
]
