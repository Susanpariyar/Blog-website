
from django.shortcuts import render, redirect, get_object_or_404
from .models import Post, Comment, Profile, Bookmark
from .forms import RegisterForm

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator

def home(request):

    query = request.GET.get('q')

    if query:

        posts_list = Post.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query)
        ).order_by('-created_at')

        featured_post = None

    else:

        posts_list = Post.objects.all().order_by('-created_at')
        featured_post = posts_list.first()

    paginator = Paginator(posts_list, 5)   # Show 5 posts per page

    page_number = request.GET.get('page')

    posts = paginator.get_page(page_number)

    # Recent Posts
    recent_posts = Post.objects.order_by('-created_at')[:50]

    # Popular Posts (Most Liked)
    popular_posts = (
        Post.objects
        .annotate(total_likes=Count('likes'))
        .order_by('-total_likes', '-created_at')[:50]
    )

    return render(request, 'blog/home.html', {

        'posts': posts,

        'query': query,

        'recent_posts': recent_posts,

        'popular_posts': popular_posts,

        'featured_post': featured_post,

    })


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all().order_by('-created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        content = request.POST.get('content')
        if content:
            Comment.objects.create(
                post=post,
                user=request.user,
                content=content
            )
            messages.success(request, "Comment added successfully!")
            return redirect('post_detail', pk=pk)

    related_posts = Post.objects.filter(category=post.category).exclude(pk=post.pk).order_by('-created_at')[:3]


    is_bookmarked = False

    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user,
            post=post
        ).exists()


    return render(request, 'blog/post_detail.html', {
        'post': post,
        'comments': comments,
        'related_posts': related_posts,
        'is_bookmarked': is_bookmarked,
    })




def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(request, "Account created successfully!")

            return redirect('login')

    else:
        form = RegisterForm()

    return render(request, 'blog/register.html', {
        'form': form
    })
  



@login_required
def create_post(request):
    if not request.user.is_staff:
        messages.error(request, "Only admin can create posts.")
        return redirect('home')

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        image = request.FILES.get('image')
        category = request.POST.get('category')

        Post.objects.create(
            title=title,
            content=content,
            image=image,
            author=request.user,
            category=category
        )

        messages.success(request, "Post created successfully!")
        return redirect('home')

    return render(request, 'blog/create_post.html')


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if not request.user.is_staff:
        messages.error(request, "Only admin can edit posts.")
        return redirect('post_detail', pk=pk)

    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.category = request.POST.get('category')

        if request.FILES.get('image'):
            post.image = request.FILES.get('image')

        post.save()
        messages.success(request, "Post updated successfully!")
        return redirect('post_detail', pk=pk)

    return render(request, 'blog/edit_post.html', {
        'post': post
    })

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # only admin/staff can delete posts
    if not request.user.is_staff:
        messages.error(request, "Only admin can delete posts.")
        return redirect('post_detail', pk=pk)

    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('home')

    return redirect('post_detail', pk=pk)



@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)

    return redirect('post_detail', pk=pk)



def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=profile_user)
    posts = Post.objects.filter(author=profile_user).order_by('-created_at')
    total_posts = posts.count()

    return render(request, 'blog/profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'posts': posts,
        'total_posts': total_posts,
    })




@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        bio = request.POST.get('bio')
        image = request.FILES.get('image')

        profile.bio = bio

        if image:
            profile.image = image

        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile', username=request.user.username)

    return render(request, 'blog/edit_profile.html', {
        'profile': profile
    })


@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if request.user != comment.user:
        messages.error(request, "You can only edit your own comment.")
        return redirect('post_detail', pk=comment.post.pk)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            comment.content = content
            comment.save()
            messages.success(request, "Comment updated successfully!")

        return redirect('post_detail', pk=comment.post.pk)

    return render(request, 'blog/edit_comment.html', {
        'comment': comment
    })


@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if request.user != comment.user:
        messages.error(request, "You can only delete your own comment.")
        return redirect('post_detail', pk=comment.post.pk)

    if request.method == 'POST':
        post_pk = comment.post.pk
        comment.delete()
        messages.success(request, "Comment deleted successfully!")
        return redirect('post_detail', pk=post_pk)

    return redirect('post_detail', pk=comment.post.pk)





from django.core.paginator import Paginator
def category_posts(request, category_name):
    posts_list = Post.objects.filter(category=category_name).order_by('-created_at')

    paginator = Paginator(posts_list, 4)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    recent_posts = Post.objects.order_by('-created_at')[:5]

    return render(request, 'blog/category_posts.html', {
        'posts': posts,
        'category_name': category_name,
        'recent_posts': recent_posts,
    })




def categories(request):
    categories = Post.objects.values_list('category', flat=True).distinct()

    return render(request, 'blog/categories.html', {
        'categories': categories
    })


def search_posts(request):
    query = request.GET.get('q', '').strip()
    posts_list = Post.objects.none()

    if query:
        category_posts = Post.objects.filter(category__iexact=query).order_by('-created_at')

        if category_posts.exists():
            posts_list = category_posts
        else:
            posts_list = Post.objects.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query)
            ).order_by('-created_at')

    paginator = Paginator(posts_list, 4)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    recent_posts = Post.objects.order_by('-created_at')[:5]

    return render(request, 'blog/search_results.html', {
        'query': query,
        'posts': posts,
        'recent_posts': recent_posts,
    })



@login_required
def toggle_bookmark(request, pk):
    post = get_object_or_404(Post, pk=pk)

    bookmark = Bookmark.objects.filter(
        user=request.user,
        post=post
    )

    if bookmark.exists():
        bookmark.delete()
        messages.success(request, "Bookmark removed.")
    else:
        Bookmark.objects.create(
            user=request.user,
            post=post
        )
        messages.success(request, "Post bookmarked successfully!")

    return redirect('post_detail', pk=pk)


@login_required
def bookmarked_posts(request):
    bookmarks = Bookmark.objects.filter(
        user=request.user
    ).select_related('post').order_by('-created_at')

    return render(request, 'blog/bookmarked_posts.html', {
        'bookmarks': bookmarks,
    })



def about(request):
    return render(request, 'blog/about.html')



def contact(request):
    return render(request, 'blog/contact.html')