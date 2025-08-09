from django.shortcuts import render, get_object_or_404
from django.db.models import F
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Post, SubPost, Like
from .serializers import PostSerializer, SubPostSerializer
from .permissions import IsAuthenticatedOrReadOnly


# работа с постами
class PostListCreateApiView(ListCreateAPIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = PostSerializer

    def get_queryset(self):
        return Post.objects.all().order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, many=isinstance(request.data, list))
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostRetrieveUpdateDestroyApiView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = PostSerializer
    queryset = Post.objects.all()
    lookup_field = 'pk'


# работа с сабпостами
class SubPostListCreateApiView(ListCreateAPIView):
    serializer_class = SubPostSerializer

    def get_queryset(self):
        return SubPost.objects.all().order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, many=isinstance(request.data, list))
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)

    def perform_create(self, serializer):
        serializer.save()


class SubPostRetrieveUpdateDestroyApiView(RetrieveUpdateDestroyAPIView):
    serializer_class = SubPostSerializer
    queryset = SubPost.objects.all()
    lookup_field = 'pk'


# работа с лайками
class LikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        user = request.user

        existing_like = Like.objects.filter(post=post, user=user).first()
        if existing_like:
            liked = True
        else:
            Like.objects.create(post=post, user=user)
            liked = True

        return Response({
            'post_id': post.id,
            'liked': liked,
            'likes_count': post.likes.count()
        })


# работа м просмотрами
class PostView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        # Атомарно увеличиваем views_count
        Post.objects.filter(pk=pk).update(views_count=F('views_count') + 1)

        # Получаем уже обновлённый пост
        post = get_object_or_404(Post, pk=pk)

        serializer = PostSerializer(post)
        return Response(serializer.data)

