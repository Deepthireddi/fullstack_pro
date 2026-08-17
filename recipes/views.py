import requests
from django.http import JsonResponse

API_KEY = "YOUR_NEW_API_KEY"   # 🔥 put your new API key

def search_recipes(request):
    query = request.GET.get('ingredients', '')

    if not query:
        return JsonResponse({"error": "Please provide ingredients"})

    # =========================
    # 🔥 MAIN API CALL
    # =========================
    url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={query}&number=10&ranking=2&ignorePantry=true&apiKey={API_KEY}"

    response = requests.get(url)

    if response.status_code != 200:
        return JsonResponse({
            "error": "API failed",
            "status": response.status_code,
            "message": response.text
        })

    data = response.json()

    # =========================
    # 🔥 FILTER RECIPES
    # =========================
    filtered_recipes = []

    for item in data:   # 🔥 LOOP START (IMPORTANT)
        
        missed = item.get("missedIngredientCount", 0)

        # =========================
        # 🔥 CONDITION 1: ONLY YOUR INGREDIENTS
        # =========================
        if missed != 0:
            continue   # skip recipes needing extra ingredients

        # =========================
        # 🔥 CONDITION 2: INDIAN FILTER (ADD HERE)
        # =========================
        title = item.get("title", "").lower()

        indian_keywords = ["curry", "masala", "dal", "rice", "paneer", "chicken", "sabzi"]

        if not any(word in title for word in indian_keywords):
            continue   # skip non-indian recipes

        # =========================
        # ✅ ADD VALID RECIPE
        # =========================
        filtered_recipes.append(item)

    # =========================
    # ❌ IF NO RECIPES FOUND
    # =========================
    if not filtered_recipes:
        return JsonResponse({
            "message": "No exact Indian recipes found with given ingredients"
        })

    # =========================
    # 🔥 GET DETAILS
    # =========================
    results = []

    for item in filtered_recipes:

        recipe_id = item.get("id")

        details_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={API_KEY}"
        details_res = requests.get(details_url)

        ingredients_list = []
        instructions = "No instructions available"

        if details_res.status_code == 200:
            details_data = details_res.json()

            # 🔥 ingredients list
            ingredients_list = [
                ing["original"] for ing in details_data.get("extendedIngredients", [])
            ]

            # 🔥 instructions
            instructions = details_data.get("instructions", "No instructions available")

        results.append({
            "name": item.get("title"),
            "image": item.get("image"),
            "used": item.get("usedIngredientCount"),
            "missed": item.get("missedIngredientCount"),
            "ingredients": ingredients_list,
            "instructions": instructions
        })

    return JsonResponse(results, safe=False)
