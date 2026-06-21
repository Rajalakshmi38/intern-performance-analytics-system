// MOBILE MENU
const menuIcon = document.getElementById("menu-icon");
const navbar = document.getElementById("navbar");

menuIcon.addEventListener("click", () => {
  navbar.classList.toggle("active");
});

function closeMenu() {
   navbar.classList.remove("active");
}

// LOGIN MODAL
const loginModal = document.getElementById("loginModal");

function openLogin() {
  loginModal.style.display = "flex";
}

function closeLogin() {
  loginModal.style.display = "none";
}

// CLOSE MODAL WHEN CLICK OUTSIDE
window.onclick = function(event) {
  if (event.target == loginModal) {
    loginModal.style.display = "none";
  }
}

// CONTACT FORM ALERT

function togglePassword() {

    const password = document.getElementById("password");
    const icon = document.getElementById("togglePassword");

    if(password.type === "password"){

        password.type = "text";
        icon.classList.remove("fa-eye");
        icon.classList.add("fa-eye-slash");

    }else{

        password.type = "password";
        icon.classList.remove("fa-eye-slash");
        icon.classList.add("fa-eye");

    }
}

setTimeout(function() {
    const msg = document.getElementById("successMessage");

    if(msg){
        msg.style.opacity = "0";

        setTimeout(() => {
            msg.remove();
        }, 500);
    }
}, 3000);

const errorMsg = document.getElementById("loginError");

if(errorMsg){
    setTimeout(() => {
        errorMsg.style.display = "none";
    }, 3000);
}

const shouldOpenLogin = "{{ openLogin|default('False') }}";

if(shouldOpenLogin === "True"){
    document.getElementById("loginModal").style.display = "flex";
}