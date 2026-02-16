import requests
from django.http import JsonResponse

API_KEY = "51a69360783e456a9c507ab590cd93d1"

def search_recipes(request):
    # 1. Get ingredients from URL
    query = request.GET.get('ingredients', '')

    # 2. If no input
    if not query:
        return JsonResponse({"error": "Please provide ingredients"}, status=400)

    # 3. Call Spoonacular API
    url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={query}&number=5&apiKey={API_KEY}"
    response = requests.get(url)

    if response.status_code != 200:
        return JsonResponse({
            "error": "API failed",
            "status_code": response.status_code,
            "response": response.text
        }, status=500)

    data = response.json()

    # 4. Prepare result lists
    exact_recipes = []
    near_recipes = []
    all_recipes = []

    # 5. Loop recipes
    for item in data:
        recipe = {
            "id": item.get("id"),
            "name": item.get("title"),
            "image": item.get("image"),
            "used": item.get("usedIngredientCount"),
            "missed": item.get("missedIngredientCount")
        }

        all_recipes.append(recipe)

        if recipe["missed"] == 0:
            exact_recipes.append(recipe)
        elif recipe["missed"] <= 2:
            near_recipes.append(recipe)

    # 6. Choose best recipes
    if exact_recipes:
        selected = exact_recipes
    elif near_recipes:
        selected = near_recipes
    else:
        selected = all_recipes

    # 7. If nothing found
    if not selected:
        return JsonResponse([], safe=False)

    final_data = []

    # 8. Get details for each recipe
    for item in selected:
        recipe_id = item["id"]

        details_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={API_KEY}"
        details_response = requests.get(details_url)

        ingredients_list = []
        instructions = "No instructions available"

        if details_response.status_code == 200:
            details = details_response.json()

            # ingredients list
            ingredients_list = [
                ing["original"] for ing in details.get("extendedIngredients", [])
            ]

            # instructions
            instructions = details.get("instructions", "No instructions available")

        final_data.append({
            "name": item["name"],
            "image": item["image"],
            "used": item["used"],
            "missed": item["missed"],
            "ingredients": ingredients_list,
            "instructions": instructions
        })

    # 9. Return JSON (IMPORTANT)
    return JsonResponse(final_data, safe=False)
