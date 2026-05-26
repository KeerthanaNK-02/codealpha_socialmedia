from django.urls import path
from . import views

urlpatterns = [

    path('', views.auth_page, name='auth'),

    path('home/', views.home, name='home'),

    path('logout/', views.user_logout, name='logout'),

    path('create/', views.create_post, name='create_post'),

    path('like/<int:id>/', views.like_post, name='like_post'),

    path('comment/<int:id>/', views.add_comment, name='add_comment'),

    path('delete/<int:id>/', views.delete_post, name='delete_post'),

    path(
        'profile/',
        views.profile,
        name='profile'
    ),

    path(
        'delete-profile-pic/',
        views.delete_profile_pic,
        name='delete_profile_pic'
    ),

    path(
        'create-story/',
        views.create_story,
        name='create_story'
    ),

    path(
        'story/<int:story_id>/',
        views.story_view,
        name='story_view'
    ),

    path(
        'delete-story/<int:story_id>/',
        views.delete_story,
        name='delete_story'
    ),

    path(
    'search-users/',
    views.search_users_ajax,
    name='search_users_ajax'
),

path(
    'follow/<int:user_id>/',
    views.follow_user,
    name='follow_user'
),
path(
    'user/<str:username>/',
    views.user_profile,
    name='user_profile'
),
path(
    'followers/<str:username>/',
    views.followers_list,
    name='followers_list'
),

path(
    'following/<str:username>/',
    views.following_list,
    name='following_list'
),
path(
    'delete-comment/<int:comment_id>/',
    views.delete_comment,
    name='delete_comment'
),
]