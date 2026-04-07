from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Word(models.Model):
    LEVEL_CHOICES  = (
        ('easy', 'Easy'), 
        ('medium', 'Medium'),
        ('hard', 'Hard')
    )

    word = models.CharField(max_length=100)
    meaning = models.TextField()
    example = models.TextField()
    synonym = models.CharField(max_length=100, blank=True, null=True)
    pronunciation = models.CharField(max_length=100, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='words')
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='easy')
    is_daily_word = models.BooleanField(default=False)
    added_by_ai = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.word    




# Create your models here.
