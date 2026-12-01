from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Post, Comment, Profile
from .serializers import RegisterSerializer, ProfileUpdateSerializer, PostSerializer, CommentSerializer


def home_view(request):
    return render(request, "social/index.html")


@api_view(["POST"])
@permission_classes([AllowAny])
def register_api(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        login(request, user)
        return Response({"message": "Conta criada!", "username": user.username}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([AllowAny])
def login_api(request):
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return Response({"message": "Logado com sucesso!", "username": user.username})
    return Response({"error": "Usuário ou senha inválidos."}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def logout_api(request):
    logout(request)
    return Response({"message": "Deslogado."})


@api_view(["GET", "PATCH"])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def profile_api(request):
    profile = request.user.profile
    if request.method == "GET":
        following = [{"id": p.user.id, "username": p.user.username, "name": p.user.first_name or p.user.username} for p in profile.following.all()]
        followers = [{"id": p.user.id, "username": p.user.username, "name": p.user.first_name or p.user.username} for p in profile.followers.all()]
        return Response({
            "id": request.user.id,
            "username": request.user.username,
            "first_name": request.user.first_name or request.user.username,
            "avatar": profile.avatar.url if profile.avatar else None,
            "following": following,
            "followers": followers,
        })

    serializer = ProfileUpdateSerializer(profile, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        if request.data.get("password"):
            login(request, request.user)
        return Response({"message": "Perfil atualizado!"})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
def users_list_api(request):
    users = User.objects.exclude(id=request.user.id)
    following_ids = set(request.user.profile.following.values_list("user_id", flat=True))
    data = [
        {
            "id": u.id,
            "username": u.username,
            "name": u.first_name or u.username,
            "avatar": u.profile.avatar.url if u.profile.avatar else None,
            "is_following": u.id in following_ids,
        }
        for u in users
    ]
    return Response(data)


@api_view(["POST"])
def toggle_follow_api(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        return Response({"error": "Você não pode seguir a si mesmo."}, status=status.HTTP_400_BAD_REQUEST)

    target_profile = target_user.profile
    my_profile = request.user.profile

    if my_profile.following.filter(id=target_profile.id).exists():
        my_profile.following.remove(target_profile)
        following = False
    else:
        my_profile.following.add(target_profile)
        following = True

    return Response({"following": following})


@api_view(["GET", "POST"])
def feed_api(request):
    if request.method == "GET":
        # Exibe postagens APENAS das pessoas seguidas (e as próprias para ver o que postou)
        followed_users = User.objects.filter(profile__in=request.user.profile.following.all())
        posts = Post.objects.filter(author__in=list(followed_users) + [request.user])
        serializer = PostSerializer(posts, many=True, context={"request": request})
        return Response(serializer.data)

    content = request.data.get("content", "").strip()
    if not content:
        return Response({"error": "Escreva algo para postar."}, status=status.HTTP_400_BAD_REQUEST)
    post = Post.objects.create(author=request.user, content=content)
    serializer = PostSerializer(post, context={"request": request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
def toggle_like_api(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return Response({"likes_count": post.likes.count()})


@api_view(["POST"])
def comment_api(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    content = request.data.get("content", "").strip()
    if not content:
        return Response({"error": "Comentário vazio."}, status=status.HTTP_400_BAD_REQUEST)
    comment = Comment.objects.create(post=post, author=request.user, content=content)
    return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)

