import requests
from django.http import HttpResponse

API_KEY = "38f6e44a3b1e4074806879b9ed0f7631"   # 🔥 replace with your real API key

def search_recipes(request):
    query = request.GET.get('ingredients', '')

    # 🔴 check empty input
    if not query:
        return HttpResponse("<h2>Please provide ingredients</h2>")

    # =========================
    # 🔥 CALL MAIN API
    # =========================
    url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={query}&number=5&apiKey={API_KEY}"

    response = requests.get(url)

    if response.status_code != 200:
        return HttpResponse("<h2>Error fetching recipes</h2>")

    data = response.json()

    # =========================
    # 🔥 FILTER LOGIC
    # =========================
    exact_results = []
    near_results = []
    all_results = []

    for item in data:
        missed = item.get("missedIngredientCount")

        recipe_data = {
            "id": item.get("id"),   # 🔥 IMPORTANT (needed for details API)
            "name": item.get("title"),
            "image": item.get("image"),
            "missed": missed,
            "used": item.get("usedIngredientCount")
        }

        all_results.append(recipe_data)

        if missed == 0:
            exact_results.append(recipe_data)
        elif missed <= 2:
            near_results.append(recipe_data)

    # =========================
    # 🔥 CHOOSE BEST RESULTS
    # =========================
    if exact_results:
        final_results = exact_results
        message = "<h3>🍳 Showing recipes you can cook now</h3>"
    elif near_results:
        final_results = near_results
        message = "<h3>⚠️ Showing near recipes (few ingredients missing)</h3>"
    else:
        final_results = all_results
        message = "<h3>😃 Showing all possible recipes</h3>"

    # =========================
    # 🔴 still empty
    # =========================
    if not final_results:
        return HttpResponse("<h2>No recipes found</h2>")

    # =========================
    # 🔥 DISPLAY HTML
    # =========================
    html = "<h1>🍲 Recipe Results</h1>"
    html += message

    # =========================
    # 🔥 LOOP RECIPES
    # =========================
    for item in final_results:
        recipe_id = item.get("id")

        # 🔥 CALL DETAILS API
        details_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={API_KEY}"
        details_response = requests.get(details_url)

        ingredients_list = []
        instructions = "No instructions available"

        if details_response.status_code == 200:
            details_data = details_response.json()

            # get ingredients
            ingredients_list = [
                ing["original"] for ing in details_data.get("extendedIngredients", [])
            ]

            # get instructions
            instructions = details_data.get("instructions", "No instructions available")

        # =========================
        # 🔥 SHOW DATA
        # =========================
        html += f"<h2>{item['name']}</h2>"

        if item.get("image"):
            html += f"<img src='{item['image']}' width='250'><br>"

        html += f"<p><b>Used Ingredients:</b> {item['used']}</p>"
        html += f"<p><b>Missing Ingredients:</b> {item['missed']}</p>"

        # 🔥 Ingredients list
        html += "<h4>🧂 Ingredients:</h4><ul>"
        for ing in ingredients_list:
            html += f"<li>{ing}</li>"
        html += "</ul>"

        # 🔥 Instructions
        html += "<h4>👩‍🍳 Instructions:</h4>"
        html += f"<p>{instructions}</p>"

        html += "<hr>"

    return HttpResponse(html)
