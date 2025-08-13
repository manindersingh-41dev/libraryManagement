from django.contrib.auth import models as djangoModel
from . import models
from django.db.models.signals import post_save

def completeProfile(sender, instance, created, *args, **kwargs):
    if created:
        print(f"\n\n{instance}")
        models.Member.objects.create(user=instance)
        

post_save.connect(completeProfile,sender=djangoModel.User)