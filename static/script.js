// Get page elements
const athleteInput = document.getElementById("athlete");
const goalInput = document.getElementById("goal");
const generateBtn = document.getElementById("generateBtn");
const output = document.getElementById("output");

generateBtn.addEventListener("click", async () => {
    const athlete = athleteInput.value.trim();
    const goal = goalInput.value.trim();

    if (!athlete || !goal) {
        output.innerHTML = "<p>Please fill in both fields.</p>";
        return;
    }

    output.innerHTML = "<p>Generating workout...</p>";

    try {
        const response = await fetch("/workout", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                athlete,
                goal
            })
        });

        const data = await response.json();

        if (data.error) {
            output.innerHTML = `<p>Error: ${data.error}</p>`;
        } else {
            output.innerHTML = `<pre>${data.workout}</pre>`;
        }
    } catch (err) {
        output.innerHTML = "<p>Could not connect to the server.</p>";
    }
});