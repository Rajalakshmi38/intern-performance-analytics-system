function resetForm(){
  document.querySelectorAll("input").forEach(input=>{
  input.value="";
});

document.getElementById("grade").innerHTML=
"Performance Grade";
}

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
