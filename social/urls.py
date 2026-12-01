from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("api/register/", views.register_api),
    path("api/login/", views.login_api),
    path("api/logout/", views.logout_api),
    path("api/profile/", views.profile_api),
    path("api/users/", views.users_list_api),
    path("api/users/<int:user_id>/follow/", views.toggle_follow_api),
    path("api/posts/", views.feed_api),
    path("api/posts/<int:post_id>/like/", views.toggle_like_api),
    path("api/posts/<int:post_id>/comment/", views.comment_api),
]
