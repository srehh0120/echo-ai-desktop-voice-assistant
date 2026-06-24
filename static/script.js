document
.getElementById("ask-btn")
.addEventListener("click", async function() {

    let question =
    document.getElementById("question").value;

    document.getElementById("response").innerHTML ="🤔 Thinking...";

    let response = await fetch('/ask', {method: 'POST',headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question: question})});

    let data = await response.json();

    document.getElementById("response").innerHTML = data.answer || data.error;
});


document.getElementById("mic-btn").addEventListener("click", function() {

    const recognition =new webkitSpeechRecognition();

    recognition.lang = "en-US";

    recognition.onresult = function(event) {

        const speechText =event.results[0][0].transcript;

        console.log("You said:", speechText);

        document.getElementById("question").value =speechText;
    };

    recognition.onerror = function(event) {
        console.log("Error:", event.error);
    };

    recognition.start();

});
document
.getElementById("speak-btn")
.addEventListener("click", function() {

    let text =
    document.getElementById("response").innerText;

    if (!text) {
        alert("No response available to read.");
        return;
    }

    let speech =
    new SpeechSynthesisUtterance(text);

    speech.lang = "en-US";
    speech.rate = 1;
    speech.pitch = 1;
    speech.volume = 1;

    speechSynthesis.speak(speech);
 
});
document
.getElementById("stop-btn")
.addEventListener("click", function() {

    speechSynthesis.cancel();

});
document
.getElementById("clear-btn")
.addEventListener("click", async function(){

    await fetch('/clear');

    document.getElementById("response").innerHTML =
    "History Cleared";

});