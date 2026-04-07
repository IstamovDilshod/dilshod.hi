from django.urls import path
from . import views
from .views import categories

urlpatterns = [
    path("", views.index, name='home'),
    path('categories/', categories, name='categories'),
    path('words/', views.words, name='words'),
    path('category/<int:category_id>/words/', views.category_words, name='category_words'),
    path('register/', views.register, name='register'),
    path('ai-add-words/', views.ai_add_words, name='ai_add_words'),
    path('search/', views.search_words, name='search_words'),
    path('dictionary/', views.dictionary_lookup, name='dictionary_lookup'),
    path('add-word/', views.add_word, name='add_word'),

    

]