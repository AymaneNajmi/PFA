from django.urls import path, include
from rest_framework import routers
from . import views

app_name = "conteneurs"

router = routers.DefaultRouter()
router.register(r"api/conteneurs", views.ConteneurViewSet)

urlpatterns = [
    path("", views.home, name="home"),
    path("conteneurs/", views.ConteneurListView.as_view(), name="list"),
    path("conteneurs/new/", views.ConteneurCreateView.as_view(), name="create"),
    path("conteneurs/<int:pk>/", views.ConteneurDetailView.as_view(), name="detail"),
    path("conteneurs/<int:pk>/edit/", views.ConteneurUpdateView.as_view(), name="update"),
    path("conteneurs/<int:pk>/delete/", views.ConteneurDeleteView.as_view(), name="delete"),
    path("", include(router.urls)),
    # auth
    path("signup/", views.signup_view, name='signup'),
    path("login/", views.login_view, name='login'),
    path("logout/", views.logout_view, name='logout'),
]
