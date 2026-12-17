function searchBus() {
    let location = document.getElementById("location").value;

    fetch("/search_bus", {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: "location=" + location
    })
        .then(response => response.json())
        .then(data => {
            let result = document.getElementById("result");
            result.innerHTML = "";

            if (data.buses.length === 0) {
                result.innerHTML = "<li>No buses found</li>";
            } else {
                data.buses.forEach(bus => {
                    let li = document.createElement("li");
                    li.innerText = bus[0] + " → " + bus[1];
                    result.appendChild(li);
                });
            }
        });
}
function loadFuelCost() {
    let grid = document.getElementById("fuelCardsGrid");
    if (!grid) return;

    // Show loading state
    grid.innerHTML = '<div class="loading-state" style="text-align: center; width: 100%; padding: 20px; color: #888;"><p>Updating fuel costs...</p></div>';

    fetch("/fuel_cost")
        .then(response => response.json())
        .then(data => {
            let totalText = document.getElementById("totalFuelText");
            grid.innerHTML = "";

            let totalMonthly = 0;

            data.fuel.forEach(bus => {
                totalMonthly += bus.monthly_cost;
                let card = document.createElement("div");
                card.className = "fuel-stat-card";

                card.innerHTML = `
                <div class="bus-id-badge">${bus.bus_number}</div>
                <div class="cost-info">
                    <div class="cost-item">
                        <span class="cost-label">Daily</span>
                        <span class="cost-value">₹${bus.daily_cost.toLocaleString()}</span>
                    </div>
                    <div class="cost-item">
                        <span class="cost-label">Monthly</span>
                        <span class="cost-value highlight">₹${bus.monthly_cost.toLocaleString()}</span>
                    </div>
                </div>
            `;

                grid.appendChild(card);
            });

            if (totalText) {
                totalText.innerText = "Total Monthly: ₹" + totalMonthly.toLocaleString();
            }
        });
}
let lat = 16.4419;   // starting latitude (Vadlamudi area)
let lng = 80.6206;   // starting longitude

let trackingInterval = null;

function startTracking() {
    if (trackingInterval) {
        clearInterval(trackingInterval);
    }

    let busMarker = document.getElementById("liveBus");
    let gpsOutput = document.getElementById("gpsOutput");
    let busSelect = document.getElementById("busSelect");
    let busNum = busSelect ? busSelect.value : "VU-01";

    let position = 5;

    trackingInterval = setInterval(() => {
        position += 1;
        if (position > 95) position = 5; // loop simulation

        if (busMarker) {
            busMarker.style.left = position + "%";
        }

        lat += (Math.random() * 0.0002);
        lng += (Math.random() * 0.0002);

        if (gpsOutput) {
            gpsOutput.innerText =
                "Bus " + busNum +
                " location → Lat: " + lat.toFixed(5) +
                ", Lng: " + lng.toFixed(5);
        }
    }, 1000);
}
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });

    // Show the selected section
    const target = document.getElementById(sectionId);
    if (target) {
        target.classList.add('active');
    }

    // Update active nav link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    // Find the link that corresponds to this section
    // Example: dashboardSection -> nav-dashboard
    const baseName = sectionId.replace('Section', '').toLowerCase();
    const navId = 'nav-' + baseName;
    const activeLink = document.getElementById(navId);
    if (activeLink) {
        activeLink.classList.add('active');
    }
}

function openTracking() {
    let busNum = document.getElementById("busSelect").value;
    alert("Tracking started for selected bus: " + busNum);
}

function sendChat() {
    sendMessage();
}

function sendMessage() {
    let input = document.getElementById("chatInput");
    let text = input.value.trim();
    if (text === "") return;

    appendMessage("user", text);
    input.value = "";

    let response = processBotResponse(text.toLowerCase());
    
    setTimeout(() => {
        appendMessage("bot", response);
        speakResponse(response, "en-US");
    }, 600);
}

function appendMessage(sender, text) {
    let chatBox = document.getElementById("chatMessages");
    if (!chatBox) return;
    let msgDiv = document.createElement("div");
    msgDiv.className = "msg " + (sender === "user" ? "user" : "bot");
    msgDiv.innerHTML = `<p>${text}</p>`;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function processBotResponse(query) {
    if (query.includes("bus")) {
        return "Your bus is on the way";
    } else if (query.includes("route")) {
        return "Route info available";
    } else {
        return "Please ask about transport";
    }
}

function startAssistant() {
    let lang = document.getElementById("language").value;
    let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = lang;
    recognition.start();

    recognition.onresult = function (event) {
        let speech = event.results[0][0].transcript.toLowerCase();
        appendMessage("user", speech);
        let response = processBotResponse(speech);
        setTimeout(() => {
            appendMessage("bot", response);
            speakResponse(response, lang);
        }, 600);
    };
}

function speakResponse(text, lang) {
    let msg = new SpeechSynthesisUtterance(text);
    msg.lang = lang;
    speechSynthesis.speak(msg);
}
function togglePassword(fieldId) {
    let field = document.getElementById(fieldId);

    if (field.type === "password") {
        field.type = "text";
    } else {
        field.type = "password";
    }
}

// -------- SOCIAL AUTH HANDLERS --------
let generatedOTP = null;

function handlePhoneLogin() {
    document.getElementById("phoneModal").style.display = "flex";
}

function closePhoneModal() {
    document.getElementById("phoneModal").style.display = "none";
}

function sendOTP() {
    let phone = document.getElementById("phoneNumber").value;
    if (phone.length < 10) {
        alert("Please enter a valid 10-digit number.");
        return;
    }

    // Generate random 6-digit OTP
    generatedOTP = Math.floor(100000 + Math.random() * 900000).toString();
    console.log("DEMO OTP for " + phone + ": " + generatedOTP);

    alert("OTP sent to " + phone + "! Check browser console for the code.");

    document.getElementById("phoneInputSection").style.display = "none";
    document.getElementById("otpInputSection").style.display = "block";
}

function verifyOTP() {
    let userOTP = document.getElementById("otpValue").value;

    if (userOTP === generatedOTP) {
        alert("OTP Verified Successfully!");
        // Redirect to a specialized phone login route or just demo login
        window.location.href = "/login_phone";
    } else {
        alert("Invalid OTP! Please try again.");
    }
}

function handleSocialLogin(provider) {
    const overlay = document.getElementById("socialLoading");
    const text = document.getElementById("socialLoadingText");

    text.innerText = "Connecting to " + provider + "...";
    overlay.style.display = "flex";

    setTimeout(() => {
        if (provider === 'Google') {
            window.location.href = "/login_google";
        } else {
            alert(provider + " login simulation complete!");
            overlay.style.display = "none";
        }
    }, 2000);
}

function handleEmailFocus() {
    let emailInput = document.querySelector('input[name="email"]');
    if (emailInput) {
        emailInput.focus();
        emailInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

document.addEventListener("DOMContentLoaded", function () {
    // Initialize Dashboard Features
    startTracking();
    loadFuelCost();

    const emailInput = document.getElementById("emailInput");
    const suggestionBox = document.getElementById("emailSuggestions");

    emailInput.addEventListener("input", function () {
        const value = emailInput.value;

        if (value.length < 1) {
            suggestionBox.innerHTML = "";
            return;
        }

        fetch(`/suggest_email?q=${value}`)
            .then(response => response.json())
            .then(data => {
                suggestionBox.innerHTML = "";

                data.emails.forEach(email => {
                    const div = document.createElement("div");
                    div.textContent = email;
                    div.classList.add("suggestion-item");

                    div.addEventListener("click", function () {
                        emailInput.value = email;
                        suggestionBox.innerHTML = "";
                    });

                    suggestionBox.appendChild(div);
                });
            });
    });

    const forgotForm = document.getElementById("forgotForm");
    if (forgotForm) {
        forgotForm.addEventListener("submit", function (e) {
            e.preventDefault();
            const overlay = document.getElementById("loadingOverlay");
            forgotForm.style.display = "none";
            overlay.style.display = "block";
            setTimeout(() => {
                forgotForm.submit();
            }, 2000);
        });
    }
});