/* THEME */

    let themeSelect = document.getElementById("themeSelect");

    function saveSettings(){

    let theme=document.getElementById("themeSelect").value;

    if(theme==="Dark"){
        document.body.classList.add("dark-theme");
    }
    else{
        document.body.classList.remove("dark-theme");
    }

    document.getElementById("settingsMsg").innerHTML=
    "Settings Saved Successfully!";

    setTimeout(() => {
    document.getElementById("settingsMsg").innerHTML="";
    }, 3000);
   }

  

    function togglePassword(id,icon){

    let input=document.getElementById(id);

    if(input.type==="password"){
        input.type="text";
        icon.classList.remove("fa-eye-slash");
        icon.classList.add("fa-eye");
    }
    else{
        input.type="password";
        icon.classList.remove("fa-eye");
        icon.classList.add("fa-eye-slash");
    }
}


// Profile Image Preview

document.getElementById("profileImage")
.addEventListener("change", function(){

    let file = this.files[0];

    if(file){

        let reader = new FileReader();

        reader.onload = function(e){
            document.getElementById("profilePreview")
            .src = e.target.result;
        };

        reader.readAsDataURL(file);
    }
});



document.addEventListener("DOMContentLoaded", function () {

    const message = document.getElementById("passwordMessage");

    if (message) {

        setTimeout(function () {

            message.style.transition = "opacity 0.5s";
            message.style.opacity = "0";

            setTimeout(function () {
                message.remove();
            }, 500);

        }, 3000);

    }

});

function toggleSidebar() {

    if (window.innerWidth > 768) {
        return;
    }

    document.getElementById("sidebar").classList.toggle("active");
    document.getElementById("overlay").classList.toggle("active");
}

document.getElementById("overlay").addEventListener("click", function () {
    document.getElementById("sidebar").classList.remove("active");
    document.getElementById("overlay").classList.remove("active");
});

function logout() {
    window.location.href = "/logout";
}
