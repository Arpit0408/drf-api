from django.db import models

class CustomUser(models.Model):
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    phone = models.CharField(max_length=15, blank=True)
    role = models.CharField(max_length=20, default='user')
    refresh_token = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_authenticated(self):
        # DRF ke IsAuthenticated permission ko batane ke liye ki yeh logged-in user hai
        return True

    def __str__(self):
        return self.username