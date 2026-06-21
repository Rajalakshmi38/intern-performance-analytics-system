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

// ADD INTERN PAGE

function openAddInternPage() {

  window.location.href = "/add_intern";

}

// VARIABLES
  

  const rowsPerPage = 5;

  let currentPage = 1;

  const tableBody =
  document.querySelector("#internTable tbody");

  let allRows =
  Array.from(tableBody.querySelectorAll("tr"));

// FILTER + PAGINATION

function getFilteredRows() {

  const nameValue =
  document
    .getElementById("nameFilter")
    .value
    .toLowerCase();

  const departmentValue =
  document
    .getElementById("departmentFilter")
    .value;

  return allRows.filter((row) => {

    const internName =
    row.cells[1].textContent.toLowerCase();

    const department =
    row.cells[2].textContent;

    const nameMatch =
    internName.includes(nameValue);

    const departmentMatch =
    departmentValue === "all" ||
    department === departmentValue;

    return nameMatch && departmentMatch;

  });

}

// DISPLAY TABLE

function displayTable() {

  allRows.forEach((row) => {
    row.style.display = "none";
  });

  const filteredRows =
  getFilteredRows();

  const start =
  (currentPage - 1) * rowsPerPage;

  const end =
  start + rowsPerPage;

  filteredRows
    .slice(start, end)
    .forEach((row) => {

      row.style.display =
      "";

    });

  updatePagination(filteredRows.length);

  updateTotalInterns(filteredRows.length);

}

// ============================
// TOTAL INTERNS
// ============================

function updateTotalInterns(total) {

  document.getElementById(
    "totalInterns"
  ).textContent =
  `Total Interns: ${total}`;

}

// PAGINATION

function updatePagination(totalRows) {

  const totalPages =
      Math.ceil(totalRows / rowsPerPage);

  const pageNumbers =
      document.getElementById("pageNumbers");

  pageNumbers.innerHTML = "";

  for(let i = 1; i <= totalPages; i++){

      const btn =
          document.createElement("button");

      btn.innerText = i;

      btn.classList.add("page-btn");

      if(i === currentPage){
          btn.classList.add("active-page");
      }

      btn.addEventListener("click", function(){

          currentPage = i;

          displayTable();

      });

      pageNumbers.appendChild(btn);

  }
}


// PREVIOUS BUTTON

  document.getElementById("prevBtn")
  .addEventListener(
    "click",
    function () {

      if (currentPage > 1) {

        currentPage--;

        displayTable();

      }

    }
  );

// NEXT BUTTON

document
.getElementById("nextBtn")
.addEventListener(
  "click",
  function () {

    const totalRows =
    getFilteredRows().length;

    const totalPages =
    Math.ceil(
      totalRows /
      rowsPerPage
    );

    if (
      currentPage <
      totalPages
    ) {

      currentPage++;

      displayTable();

    }

  }
);

// NAME FILTER

document
.getElementById("nameFilter")
.addEventListener(
  "keyup",
  function () {

    currentPage = 1;

    displayTable();

  }
);

  
// DEPARTMENT FILTER

  document
  .getElementById(
    "departmentFilter"
  )
  .addEventListener(
    "change",
    function () {

      currentPage = 1;

      displayTable();

    }
  );

  
// INITIAL LOAD
  
  displayTable();

function logout() {
  window.location.href = "/logout";
}