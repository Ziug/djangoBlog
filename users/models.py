from django.db import models
from django.contrib.auth.models import User
from PIL import Image
import os
from time import sleep


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # CASCADE - если удалили User, то удалили всё что с ним связанно(посты, его профиль и т.д.), если удалили его пост(ы)/профиль, то юзер остаётся
    image = models.ImageField(default='default.png', upload_to='profile_pics')

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def save(self, *args, **kwargs):
        super(Profile, self).save(*args, **kwargs)

        img = Image.open(self.image.path)


        if img.height > 300 or img.width > 300:
            output_size = (300, 300)
            img.thumbnail(output_size)
            img.save(self.image.path)
