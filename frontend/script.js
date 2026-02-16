async function searchRecipes() {
    const ingredients = document.getElementById("ingredients").value;

    console.log("Searching:", ingredients);

    const resultDiv = document.getElementById("results");
    resultDiv.innerHTML = "Loading...";

    try {
        const response = await fetch(`http://127.0.0.1:8000/recipes/search/?ingredients=${ingredients}`);
        const data = await response.json();

        console.log("Response:", data);

        resultDiv.innerHTML = "";

        if (data.error) {
            resultDiv.innerHTML = "<p>Error fetching recipes</p>";
            return;
        }

        data.forEach(recipe => {
            const div = document.createElement("div");

            div.innerHTML = `
                <h2>${recipe.name}</h2>
                <img src="${recipe.image}" width="200"><br>

                <p><b>Used:</b> ${recipe.used}</p>
                <p><b>Missing:</b> ${recipe.missed}</p>

                <h4>Ingredients:</h4>
                <ul>
                    ${recipe.ingredients.map(i => `<li>${i}</li>`).join("")}
                </ul>

                <h4>Instructions:</h4>
                <p>${recipe.instructions}</p>

                <hr>
            `;

            resultDiv.appendChild(div);
        });

    } catch (error) {
        console.log(error);
        resultDiv.innerHTML = "Error fetching recipes";
    }
}
