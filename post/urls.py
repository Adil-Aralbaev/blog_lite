from django.urls import path

from .views import PostListCreateApiView, PostRetrieveUpdateDestroyApiView, \
                   SubPostRetrieveUpdateDestroyApiView, SubPostListCreateApiView, \
                   LikeView, PostView

urlpatterns = [
    path("api/posts/", PostListCreateApiView.as_view()),
    path("api/posts/<int:pk>/", PostRetrieveUpdateDestroyApiView.as_view()),
    path("api/subposts/", SubPostListCreateApiView.as_view()),
    path("api/subposts/<int:pk>/", SubPostRetrieveUpdateDestroyApiView.as_view()),
    path("api/posts/<int:pk>/like/", LikeView.as_view()),
    path("api/posts/<int:pk>/view/", PostView.as_view()),
]

