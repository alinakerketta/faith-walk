const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const formTitle = document.getElementById("formTitle");

const showSignup = document.getElementById("showSignup");
const showLogin = document.getElementById("showLogin");

// Show Sign Up form
showSignup.addEventListener("click", function() {

    signupForm.classList.remove("hidden");
    loginForm.classList.remove("hidden");
    formTitle.textContent = "Login";
});

// Login form demonstration 
loginForm.addEventListener("submit", function (event) {
    event.preventDefault();

    alert("Login UI is working! Backend authentication is not connected yet.");
});

// Sign Up form demonstration
signupForm.addEventListener("submit", function (event) {
    event.preventDefault();

    alert("Sign Up UI is working! Account creation requires a backend.");
});