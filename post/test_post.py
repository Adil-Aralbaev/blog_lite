import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')
import django
django.setup()

import pytest
from django.contrib.auth import get_user_model
from django.db.models import F
from rest_framework.test import APIClient
from post.models import Post, Like, SubPost

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_bulk_create_posts():
    User.objects.all().delete()
    Post.objects.all().delete()
    user = User.objects.create(username="testuser")
    posts_data = [
        Post(title=f"Post {i}", body="Test", author=user) for i in range(5)
    ]
    Post.objects.bulk_create(posts_data)
    assert Post.objects.count() == 5


@pytest.mark.django_db
def test_subposts_create(api_client):
    user = User.objects.create_user(username="testuser", password="password")
    api_client.force_authenticate(user)  # Аутентификация

    post = Post.objects.create(title="Main Post", body="Test", author=user)

    resp = api_client.post("/api/subposts/", [
        {"title": "Sub 1", "body": "Content 1", "post": post.id},
        {"title": "Sub 2", "body": "Content 2", "post": post.id},
    ], format="json")

    assert resp.status_code == 201
    assert SubPost.objects.count() == 2


@pytest.mark.django_db
def test_subposts_create_update_delete(api_client):
    user = User.objects.create_user(username="testuser", password="password")
    api_client.force_authenticate(user)  # Аутентифицируемся

    post = Post.objects.create(title="Main Post", body="Test", author=user)

    # Создаём 2 сабпоста через POST на /api/subposts/
    resp = api_client.post("/api/subposts/", [
        {"title": "Sub 1", "body": "Content 1", "post": post.id},
        {"title": "Sub 2", "body": "Content 2", "post": post.id},
    ], format="json")
    assert resp.status_code == 201
    assert SubPost.objects.count() == 2

    first = SubPost.objects.first()
    second = SubPost.objects.last()

    # Обновляем первый сабпост через PATCH на /api/subposts/<pk>/
    resp_update = api_client.patch(f"/api/subposts/{first.id}/", {
        "title": "Updated Sub 1",
        "body": "Updated content",
    }, format="json")
    assert resp_update.status_code == 200

    # Удаляем второй сабпост через DELETE на /api/subposts/<pk>/
    resp_delete = api_client.delete(f"/api/subposts/{second.id}/")
    assert resp_delete.status_code == 204  # успешное удаление

    # Создаём новый сабпост
    resp_new = api_client.post("/api/subposts/", {
        "title": "Sub 3",
        "body": "Content 3",
        "post": post.id,
    }, format="json")
    assert resp_new.status_code == 201

    # Проверяем итоговое количество и данные
    assert SubPost.objects.count() == 2
    assert SubPost.objects.filter(title="Updated Sub 1", body="Updated content").exists()
    assert SubPost.objects.filter(title="Sub 3", body="Content 3").exists()


@pytest.mark.django_db
def test_like_not_duplicated(api_client):
    user = User.objects.create_user(username="test", password="pass")
    post = Post.objects.create(title="Post", body="Test", author=user)  # <-- добавлен author
    api_client.force_authenticate(user)

    # первый лайк
    resp1 = api_client.post(f"/api/posts/{post.id}/like/")
    assert resp1.status_code == 200
    assert Like.objects.count() == 1

    # повторный лайк
    resp2 = api_client.post(f"/api/posts/{post.id}/like/")
    assert resp2.status_code == 200
    assert Like.objects.count() == 1  # лайк не дублируется


@pytest.mark.django_db(transaction=True)
def test_views_increment_atomic(api_client):
    user = User.objects.create_user(username="testuser", password="pass")
    post = Post.objects.create(title="Post", body="Test", author=user)  # <-- добавлен author
    api_client.force_authenticate(user)
    n = 10

    from concurrent.futures import ThreadPoolExecutor

    def make_request(_):
        api_client.get(f"/api/posts/{post.id}/view/")

    with ThreadPoolExecutor(max_workers=n) as executor:
        executor.map(make_request, range(n))

    post.refresh_from_db()
    assert post.views_count == n
