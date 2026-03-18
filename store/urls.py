from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'), 
    path('categories/', views.categories_list, name='categories_list'),
    path('contact/', views.contact, name='contact'),
    
]