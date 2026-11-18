from django.db import models


class Item(models.Model):
    """Record filtered by the test filters on color and size."""

    name = models.CharField(max_length=50)
    color = models.CharField(max_length=20)
    size = models.IntegerField(default=0)
