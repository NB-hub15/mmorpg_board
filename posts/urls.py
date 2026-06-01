from django.urls import path
from . import views

urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('posts/', views.PostList.as_view(), name='post_list'),
    path('posts/<int:pk>/', views.PostDetail.as_view(), name='post_detail'),
    path('posts/create/', views.PostCreate.as_view(), name='post_create'),
    path('posts/<int:pk>/edit/', views.PostUpdate.as_view(), name='post_update'),
    path('posts/<int:pk>/delete/', views.PostDelete.as_view(), name='post_delete'),
    path('posts/<int:pk>/reply/', views.ReplyCreate.as_view(), name='reply_create'),
    path('my_replies/', views.MyRepliesView.as_view(), name='my_replies'),
    path('reply/<int:pk>/accept/', views.ReplyAccept.as_view(), name='reply_accept'),
    path('reply/<int:pk>/delete/', views.ReplyDelete.as_view(), name='reply_delete'),
]