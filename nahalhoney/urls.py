"""Nahal Honey URLs: the one-page store, its order/review API, SEO files and the single owner dashboard."""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

from store import views

urlpatterns = [
    path("", views.index, name="home"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots, name="robots"),
    path("api/orders/", views.place_order, name="place_order"),
    path("api/reviews/", views.submit_review, name="submit_review"),
    path("dashboard/", views.dashboard, name="dashboard"),
    # /admin (like the reference site) opens the same single dashboard
    re_path(r"^admin/?$", RedirectView.as_view(url="/dashboard/", query_string=True)),
    path("favicon.ico", RedirectView.as_view(url=settings.STATIC_URL + "images/favicon.ico", permanent=True)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Online (Vercel) there is no separate file server: Django serves the product and
    # slide photos that are kept in the repo's media/ folder.
    urlpatterns += [re_path(r"^media/(?P<path>.+)$", serve, {"document_root": settings.MEDIA_ROOT})]
