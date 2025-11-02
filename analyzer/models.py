from django.db import models
from django.contrib.auth.models import User

class RoadImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='road_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    analyzed = models.BooleanField(default=False)
    result = models.TextField(blank=True, null=True)
    damage_ratio = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.image.name}"
