from django.urls import path
from . import views

from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', views.home, name='home'),

    path('post/<int:pk>/', views.post_detail, name='post_detail'),

    path('register/', views.register, name='register'),

    path('login/', LoginView.as_view(template_name='blog/login.html'), name='login'),

    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),

    path('profile/<str:username>/', views.profile, name='profile'),

    path('edit-profile/', views.edit_profile, name='edit_profile'),

    path('create/', views.create_post, name='create_post'),

    path('like/<int:pk>/', views.like_post, name='like_post'),

    path('post/<int:pk>/edit/', views.edit_post, name='edit_post'),

    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),

    path('comment/<int:pk>/edit/', views.edit_comment, name='edit_comment'),

    path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),

    path('category/<str:category_name>/', views.category_posts, name='category_posts'),

    path('categories/', views.categories, name='categories'),

    path('search/', views.search_posts, name='search_posts'),

    path('bookmark/<int:pk>/', views.toggle_bookmark, name='toggle_bookmark'),

    path('bookmarks/', views.bookmarked_posts, name='bookmarked_posts'),

    path('about/', views.about, name='about'),

    path('contact/', views.contact, name='contact'),


]