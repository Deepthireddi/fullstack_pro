async function searchRecipes() {
    const query = document.getElementById("ingredients").value;

    const resultDiv = document.getElementById("results");
    resultDiv.innerHTML = "⏳ Loading...";

    try {
        const response = await fetch(`http://127.0.0.1:8000/recipes/search/?ingredients=${query}`);
        const data = await response.json();

        if (data.error) {
            resultDiv.innerHTML = "❌ " + data.error;
            return;
        }

        if (data.length === 0) {
            resultDiv.innerHTML = "😔 No recipes found";
            return;
        }

        let html = "";

        data.forEach(recipe => {
            html += `
                <div style="
                    border:1px solid #ccc;
                    padding:15px;
                    margin:15px;
                    border-radius:10px;
                    box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
                ">
                    <h2>${recipe.name}</h2>

                    <img src="${recipe.image}" width="250"><br><br>

                    <b>Used Ingredients:</b> ${recipe.used} <br>
                    <b>Missing Ingredients:</b> ${recipe.missed} <br>

                    <h4>🧂 Ingredients:</h4>
                    <ul>
                        ${recipe.ingredients.map(ing => `<li>${ing}</li>`).join("")}
                    </ul>

                    <h4>👩‍🍳 Instructions:</h4>
                    <p>${recipe.instructions}</p>
                </div>
            `;
        });

        resultDiv.innerHTML = html;

    } catch (error) {
        console.log(error);
        resultDiv.innerHTML = "❌ Unable to fetch recipes";
    }
}
