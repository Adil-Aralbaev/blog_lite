from django.db import transaction
from rest_framework import serializers

from .models import Post, SubPost, Like


class SubPostSerializer(serializers.ModelSerializer):

    class Meta:
        model = SubPost
        fields = ['id', 'title', 'body', 'created_at', 'updated_at', 'post']
        read_only_fields = ['created_at', 'updated_at']


class PostSerializer(serializers.ModelSerializer):
    likes_count = serializers.SerializerMethodField()
    subposts = SubPostSerializer(many=True)

    class Meta:
        model = Post
        fields = ['id', 'title', 'body', 'author', 'created_at', 'updated_at', 'likes_count', 'views_count', 'subposts']
        read_only_fields = ['created_at', 'updated_at', 'author', 'likes_count', 'views_count']

    def get_likes_count(self, obj):
        return obj.likes.count()

    @transaction.atomic
    def create(self, validated_data):
        subposts_data = validated_data.pop('subposts', [])
        post = Post.objects.create(**validated_data)
        for sub_data in subposts_data:
            SubPost.objects.create(post=post, **sub_data)
        return post

    @transaction.atomic
    def update(self, instance, validated_data):
        subposts_data = validated_data.pop('subposts', [])
        instance.title = validated_data.get('title', instance.title)
        instance.body = validated_data.get('body', instance.body)
        instance.save()

        existing_ids = {sp.id for sp in instance.subposts.all()}
        new_ids = {sp.get('id') for sp in subposts_data if sp.get('id')}

        instance.subposts.exclude(id__in=new_ids).delete()

        for sub_data in subposts_data:
            sub_id = sub_data.get('id')
            if sub_id in existing_ids:
                subpost = instance.subposts.get(id=sub_id)
                subpost.title = sub_data.get('title', subpost.title)
                subpost.body = sub_data.get('body', subpost.body)
                subpost.save()
            else:
                sub_data.pop('id', None)
                SubPost.objects.create(post=instance, **sub_data)
        return instance
