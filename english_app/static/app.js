// "Listen" buttons: read English text aloud with the browser's built-in voice.
document.addEventListener("click", (event) => {
  const button = event.target.closest(".speak");
  if (!button || !("speechSynthesis" in window)) return;
  const utterance = new SpeechSynthesisUtterance(button.dataset.say);
  utterance.lang = "en-US";
  utterance.rate = 0.9; // a little slower, easier to follow
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
});
