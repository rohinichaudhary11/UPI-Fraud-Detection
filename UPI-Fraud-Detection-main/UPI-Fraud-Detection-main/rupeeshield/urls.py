from django.contrib import admin
from django.urls import path

from fraud import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("health", views.health, name="health"),
    path("predict", views.predict, name="predict"),
    path("api/batch-predict", views.batch_predict, name="batch-predict"),
    path("api/transactions", views.transactions, name="transactions"),
]
