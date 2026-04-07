from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Word
from django.contrib.auth.forms import UserCreationForm
from .forms import RegisterForm
from django.contrib.auth import login
from .ai_service import extract_words_with_ai
from django.db.models import Q
import requests
from django.conf import settings
from .forms import WordForm

#bu asosiy oyna yaratilgan funksiya
def index(request):
    categories = Category.objects.all()
    context = {
        'categories': categories
    }
    return render(request, 'index.html', context)


#bu categoriyalarni yaratilgan funksiya
def categories(request):
    categories = Category.objects.all()

    context = {
        'categories' : categories
    }

    return render(request, 'vocabulary/categories.html', context)



#sozlarni admin panelidan qoshivchi funksiya
def words(request):
    words = Word.objects.all()
    context = {
        'words': words
    }
    return render(request, 'words.html', context)

#sozlarni categorylarga ajratuvchi funksiya
def category_words(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    words = Word.objects.filter(category=category)

    context = {
        'category': category,
        'words': words
    }
    return render(request, 'category_words.html', context)

#royxatdan otish funksiyasi
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


#AI ishlatilgan funksiya
def ai_add_words(request):
    message = ""
    saved_words = []

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()

        if not text:
            message = "Text kiriting."
        else:
            try:
                ai_words = extract_words_with_ai(text)

                for item in ai_words:
                    category, _ = Category.objects.get_or_create(name=item["category"])

                    word_obj, created = Word.objects.get_or_create(
                        word=item["word"].strip().lower(),
                        defaults={
                            "meaning": item["meaning"].strip(),
                            "example": item["example"].strip(),
                            "synonym": item.get("synonym", "").strip(),
                            "pronunciation": item.get("pronunciation", "").strip(),
                            "category": category,
                            "level": item["level"].strip().lower(),
                            "added_by_ai": True,
                        }
                    )

                    saved_words.append(word_obj)

                message = "AI so‘zlarni muvaffaqiyatli qo‘shdi ✅"

            except Exception as e:
                message = f"Xato: {str(e)}"

    return render(request, 'ai_add_words.html', {
        'message': message,
        'saved_words': saved_words,
    })




#qidiruv tizimi
def search_words(request):
    query = request.GET.get('q', '').strip()
    results = Word.objects.none()
    api_word = None
    api_error = None

    if query:
        # 1. Avval database ichidan qidiramiz
        results = Word.objects.filter(
            Q(word__icontains=query) |
            Q(meaning__icontains=query) |
            Q(example__icontains=query)
        ).distinct()

        # 2. Agar DB da topilmasa, API dan qidiramiz
        if not results.exists():
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{query}"

            try:
                response = requests.get(url, timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    entry = data[0]

                    meanings = []
                    for meaning in entry.get("meanings", []):
                        part_of_speech = meaning.get("partOfSpeech", "")
                        definitions = meaning.get("definitions", [])

                        for d in definitions[:3]:
                            meanings.append({
                                "part_of_speech": part_of_speech,
                                "definition": d.get("definition", ""),
                                "example": d.get("example", ""),
                            })

                    api_word = {
                        "word": entry.get("word", query),
                        "phonetic": entry.get("phonetic", ""),
                        "meanings": meanings,
                    }
                else:
                    api_error = "API dan ham so'z topilmadi."

            except Exception as e:
                api_error = f"API xatolik berdi: {str(e)}"

    return render(request, 'search_results.html', {
        'query': query,
        'results': results,
        'api_word': api_word,
        'api_error': api_error,
    })



#qidiruv-tarjima-tizimi
def translate_text(text, target="uz", source="auto"):
    """
    LibreTranslate orqali matnni tarjima qiladi.
    """
    url = getattr(settings, "LIBRETRANSLATE_URL", "https://libretranslate.com/translate")
    api_key = getattr(settings, "LIBRETRANSLATE_API_KEY", "")

    payload = {
        "q": text,
        "source": source,
        "target": target,
        "format": "text",
    }

    if api_key:
        payload["api_key"] = api_key

    try:
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("translatedText", text)
    except Exception:
        return text


def get_dictionary_data(word):
    """
    Free Dictionary API dan ma'lumot oladi.
    """
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"

    try:
        response = requests.get(url, timeout=15)
        if response.status_code != 200:
            return None
        return response.json()
    except Exception:
        return None


def dictionary_lookup(request):
    query = request.GET.get("q", "").strip()

    context = {
        "query": query,
        "translated_word": "",
        "normalized_word": "",
        "phonetic": "",
        "audio": "",
        "meanings": [],
        "error": "",
    }

    if not query:
        return render(request, "dictionary_lookup.html", context)

    # 1) Foydalanuvchi yozgan so‘zni English ga normalize qilish
    # Masalan: "salom" yozsa "hello" ga aylanishi mumkin
    normalized_word = translate_text(query, target="en", source="auto").strip().lower()

    # phrase bo‘lib qolsa, birinchi so‘zni olish mumkin
    # yoki to‘liq qoldirish mumkin. Hozir sodda variant:
    normalized_word = normalized_word.split(",")[0].strip()

    # 2) Uzbek tarjima
    translated_word = translate_text(normalized_word, target="uz", source="en")

    # 3) Dictionary dan ma’no olish
    dictionary_data = get_dictionary_data(normalized_word)

    if not dictionary_data:
        context["error"] = "Bu so‘z uchun ma'lumot topilmadi."
        context["normalized_word"] = normalized_word
        context["translated_word"] = translated_word
        return render(request, "dictionary_lookup.html", context)

    entry = dictionary_data[0]

    phonetic = entry.get("phonetic", "")
    audio = ""

    phonetics = entry.get("phonetics", [])
    for p in phonetics:
        if p.get("audio"):
            audio = p.get("audio")
            break

    meanings = []
    raw_meanings = entry.get("meanings", [])

    for meaning in raw_meanings:
        part_of_speech = meaning.get("partOfSpeech", "")
        definitions = []

        for item in meaning.get("definitions", [])[:5]:
            definition_en = item.get("definition", "")
            example_en = item.get("example", "")
            synonyms = item.get("synonyms", [])[:5]

            definitions.append({
                "definition_en": definition_en,
                "definition_uz": translate_text(definition_en, target="uz", source="en") if definition_en else "",
                "example_en": example_en,
                "example_uz": translate_text(example_en, target="uz", source="en") if example_en else "",
                "synonyms": synonyms,
            })

        meanings.append({
            "part_of_speech": part_of_speech,
            "definitions": definitions,
        })

    context.update({
        "normalized_word": normalized_word,
        "translated_word": translated_word,
        "phonetic": phonetic,
        "audio": audio,
        "meanings": meanings,
    })

    return render(request, "dictionary_lookup.html", context)

def add_word(request):
    if request.method == 'POST':
        form = WordForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')   # yoki 'words', qaysi sahifaga qaytishini xohlasangiz
    else:
        form = WordForm()

    return render(request, 'add_word.html', {'form': form})






# Create your views here.
