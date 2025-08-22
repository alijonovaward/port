from django.contrib import admin
from django.urls import path, include
  # shu papkada bo'lsa to'g'ridan-to'g'ri import qilamiz

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('lner.urls'))      # Web sahifada eventlarni ko'rish
]
