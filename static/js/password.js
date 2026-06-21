function togglePassword(inputId, icon){

    let input = document.getElementById(inputId);

    if(input.type === "password"){

        input.type = "text";

        icon.classList.remove("fa-eye");
        icon.classList.add("fa-eye-slash");

    }else{

        input.type = "password";

        icon.classList.remove("fa-eye-slash");
        icon.classList.add("fa-eye");
    }
}

document.addEventListener("keydown", function(event){

    if(event.key === "Enter"){
        event.preventDefault();
        form.requestSubmit();
    }

});