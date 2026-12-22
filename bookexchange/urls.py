"""
URL configuration for bookexchange project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.db import connection
from django.http import HttpResponse
from django.urls import re_path
from django.views.static import serve

def healthz(request):
    """The load balancer calls this to see if a server and its database are working."""
    connection.ensure_connection()
    return HttpResponse('ok')

urlpatterns = [
    path("healthz", healthz),
    path("admin/", admin.site.urls),
    path("", include("book.urls")),
    # Book photos students upload
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
