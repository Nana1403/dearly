(() => {
  const button = document.getElementById("new-prompt");
  if (!button) return;
  const result = document.getElementById("generated-prompt");
  const promptText = document.getElementById("prompt-text");
  const promptInput = document.getElementById("id_prompt_used");

  button.addEventListener("click", async () => {
    button.disabled = true;
    button.textContent = "Finding a gentle question…";
    const selectedMood = document.querySelector('input[name="mood"]:checked');
    try {
      const response = await fetch(window.DEARLY_PROMPT_URL, {
        method: "POST",
        headers: {"Content-Type": "application/json", "X-CSRFToken": window.DEARLY_CSRF},
        body: JSON.stringify({category: document.getElementById("prompt-category").value, mood: selectedMood?.value || "", journal_topic: ""})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Prompt unavailable");
      promptText.textContent = data.prompt;
      result.hidden = false;
    } catch (error) {
      promptText.textContent = "What is one small moment you want to remember from today?";
      result.hidden = false;
    } finally {
      button.disabled = false;
      button.textContent = "✦ Another prompt";
    }
  });

  document.getElementById("use-prompt").addEventListener("click", () => {
    promptInput.value = promptText.textContent;
    const area = document.getElementById("id_content");
    area.focus();
    if (!area.value.trim()) area.value = `${promptText.textContent}\n\n`;
  });
})();
