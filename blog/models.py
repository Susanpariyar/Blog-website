from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='profile_pics/', default='default.png')
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


class Post(models.Model):
    CATEGORY_CHOICES = [
        ('Music', 'Music'),
        ('Guitar', 'Guitar'),
        ('Singing', 'Singing'),
        ('Piano', 'Piano'),
        ('Music Theory', 'Music Theory'),
        ('Songwriting', 'Songwriting'),
        ('Music Production', 'Music Production'),
        ('Recording', 'Recording'),
        ('Live Performance', 'Live Performance'),
        ('Tutorial', 'Tutorial'),
        ('Singers', 'Singers'),
    ]

    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='post_images/', blank=True, null=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES )   # NEW
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)            # keep this if already added
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.post.title}'









# auto create profile
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)




class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.username} bookmarked {self.post.title}"