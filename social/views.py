from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import *
from django.http import JsonResponse
from django.contrib import messages


# AUTH PAGE
def auth_page(request):

    # REGISTER
    if request.method == "POST" and 'register' in request.POST:

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if not User.objects.filter(username=username).exists():

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            Profile.objects.create(user=user)

            login(request, user)

            return redirect('home')


    # LOGIN
    if request.method == "POST" and 'login' in request.POST:

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:
            login(request, user)
            return redirect('home')

    return render(request, 'auth.html')


@login_required
def home(request):

    posts = Post.objects.all().order_by(
        '-created_at'
    )

    stories = Story.objects.all().order_by(
        '-created_at'
    )

    liked_posts = []

    for post in posts:

        if Like.objects.filter(
            user=request.user,
            post=post
        ).exists():

            liked_posts.append(post.id)

    return render(
        request,
        'home.html',
        {
            'posts': posts,
            'stories': stories,
            'liked_posts': liked_posts
        }
    )


# LOGOUT
def user_logout(request):

    logout(request)

    return redirect('auth')


# CREATE POST
@login_required
def create_post(request):

    if request.method == "POST":

        content_type = request.POST.get("type")

        # CREATE POST
        if content_type == "post":

            image = request.FILES.get("image")

            caption = request.POST.get(
                "caption"
            )

            Post.objects.create(
                user=request.user,
                image=image,
                caption=caption
            )

            return redirect("home")

        # CREATE STORY
        elif content_type == "story":

            image = request.FILES.get(
                "story_image"
            )

            caption = request.POST.get(
                "story_caption"
            )

            Story.objects.create(
                user=request.user,
                image=image,
                caption=caption
            )

            return redirect("home")

    return render(
        request,
        "create_post.html"
    )


# LIKE
@login_required
def like_post(request, id):

    post = get_object_or_404(Post, id=id)

    liked = Like.objects.filter(
        user=request.user,
        post=post
    )

    if liked.exists():

        liked.delete()

        liked_status = False

    else:

        Like.objects.create(
            user=request.user,
            post=post
        )

        liked_status = True

    return JsonResponse({

        'liked': liked_status,

        'total_likes': post.like_set.count()

    })


# COMMENT
from django.http import JsonResponse

@login_required
def add_comment(request, id):

    post = get_object_or_404(Post, id=id)

    if request.method == "POST":

        text = request.POST.get('text')

        comment = Comment.objects.create(
            user=request.user,
            post=post,
            text=text
        )

        return JsonResponse({
    "id": comment.id,
    "username": request.user.username,
    "text": comment.text
})

    return JsonResponse({
        "error": "Invalid request"
    })
# DELETE POST
@login_required
def delete_post(request, id):

    post = get_object_or_404(
        Post,
        id=id
    )

    if post.user == request.user:

        post.delete()

        messages.success(
            request,
            "Post deleted successfully."
        )

    return redirect('home')

@login_required
def profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    posts = Post.objects.filter(
        user=request.user
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=request.user
    ).count()

    following_count = Follow.objects.filter(
        follower=request.user
    ).count()

    if request.method == 'POST':

        profile.bio = request.POST.get('bio')

        if request.FILES.get('profile_pic'):

            profile.profile_pic = request.FILES.get(
                'profile_pic'
            )

        profile.save()

        return redirect('profile')

    return render(
    request,
    'profile.html',
    {
    'profile': profile,
    'posts': posts,
    'user_profile': request.user,
    'followers_count': followers_count,
    'following_count': following_count,
}
)

@login_required
def delete_profile_pic(request):

    profile = Profile.objects.get(
        user=request.user
    )

    if profile.profile_pic:

        profile.profile_pic.delete()

    profile.profile_pic = None

    profile.save()

    return redirect('profile')

@login_required
def create_story(request):

    if request.method == "POST":

        image = request.FILES.get("image")
        video = request.FILES.get("video")

        Story.objects.create(
            user=request.user,
            image=image,
            video=video
        )

        return redirect('profile')

    return redirect('profile')

from django.contrib import messages

@login_required
def delete_story(request, story_id):

    story = Story.objects.get(
        id=story_id,
        user=request.user
    )

    story.delete()

    messages.success(
        request,
        "Story deleted successfully."
    )

    return redirect('profile')

@login_required
def story_view(request, story_id):

    story = Story.objects.get(id=story_id)

    previous_story = Story.objects.filter(
        id__lt=story.id
    ).order_by('-id').first()

    next_story = Story.objects.filter(
        id__gt=story.id
    ).order_by('id').first()

    return render(
        request,
        'story_view.html',
        {
            'story': story,
            'previous_story': previous_story,
            'next_story': next_story
        }
    )

@login_required
def search_users(request):

    query = request.GET.get('q')

    users = []

    if query:

        users = User.objects.filter(
            username__icontains=query
        ).exclude(
            id=request.user.id
        )

    following_users = User.objects.filter(
        followers__follower=request.user
    )

    return render(
        request,
        'search.html',
        {
    "id": user.id,
    "username": user.username,
    "followed": True
}
    )

@login_required
def follow_user(request, user_id):

    target_user = User.objects.get(
        id=user_id
    )

    follow = Follow.objects.filter(
        follower=request.user,
        following=target_user
    )

    if follow.exists():

        follow.delete()

        status = "Follow"

    else:

        Follow.objects.create(
            follower=request.user,
            following=target_user
        )

        status = "Following"

    return JsonResponse({
        "status": status
    })

@login_required
def search_users_ajax(request):

    query = request.GET.get("q", "")

    users = []

    if query:

        results = User.objects.filter(
            username__icontains=query
        ).exclude(
            id=request.user.id
        )[:10]

        users = [
            {
                "id": user.id,
                "username": user.username
            }
            for user in results
        ]

    return JsonResponse(users, safe=False)

@login_required
def user_profile(request, username):

    target_user = User.objects.get(
        username=username
    )

    profile, created = Profile.objects.get_or_create(
        user=target_user
    )

    posts = Post.objects.filter(
        user=target_user
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=target_user
    ).count()

    following_count = Follow.objects.filter(
        follower=target_user
    ).count()

    is_following = Follow.objects.filter(
        follower=request.user,
        following=target_user
    ).exists()

    return render(
        request,
        'user_profile.html',
        {
            'target_user': target_user,
            'profile': profile,
            'posts': posts,
            'followers_count': followers_count,
            'following_count': following_count,
            'is_following': is_following
        }
    )

@login_required
def followers_list(request, username):

    profile_user = User.objects.get(
        username=username
    )

    followers = Follow.objects.filter(
        following=profile_user
    )

    return render(
        request,
        'followers.html',
        {
            'profile_user': profile_user,
            'followers': followers
        }
    )


@login_required
def following_list(request, username):

    profile_user = User.objects.get(
        username=username
    )

    following = Follow.objects.filter(
        follower=profile_user
    )

    return render(
        request,
        'following.html',
        {
            'profile_user': profile_user,
            'following': following
        }
    )

@login_required
def delete_comment(request, comment_id):

    comment = Comment.objects.get(
        id=comment_id
    )

    if comment.user == request.user:

        comment.delete()

        return JsonResponse({
            "success": True
        })

    return JsonResponse({
        "success": False
    })