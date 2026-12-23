from django.contrib import admin
from django.conf import settings
from django.urls import path, re_path
from django.views.static import serve

from fraud import views

urlpatterns = [
    path("admin/", admin.site.urls),
    re_path(r"^static/(?P<path>.*)$", serve, {"document_root": settings.STATIC_ROOT}),
    path("", views.home, name="home"),
    path("health", views.health, name="health"),
    path("predict", views.predict, name="predict"),
    path("api/batch-predict", views.batch_predict, name="batch-predict"),
    path("api/transactions", views.transactions, name="transactions"),
]
