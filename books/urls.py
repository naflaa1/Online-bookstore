from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('shop/', views.shop_view, name='shop'),
    path('book/<slug:slug>/', views.book_detail_view, name='book_detail'),
    path('category/<slug:slug>/', views.category_detail_view, name='category_detail'),
    path('author/<slug:slug>/', views.author_detail_view, name='author_detail'),
    path('categories/', views.categories_list_view, name='categories_list'),
    path('authors/', views.authors_list_view, name='authors_list'),
    path('search/', views.search_view, name='search'),
    path('review/add/<int:book_id>/', views.add_review, name='add_review'),
    path('review/delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('quick-view/<int:book_id>/', views.quick_view, name='quick_view'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('faq/', views.faq_view, name='faq'),
    path('privacy-policy/', views.privacy_policy_view, name='privacy_policy'),
    path('terms/', views.terms_view, name='terms'),
    path('shop/', views.shop, name='shop'),
]