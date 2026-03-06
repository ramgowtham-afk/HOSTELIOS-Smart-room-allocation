function showToast(message, success=true) {
    let toast = document.createElement("div");
    toast.className = "toast";
    toast.style.background = success ? "#16a34a" : "#dc2626";
    toast.innerText = message;
    document.body.appendChild(toast);
    toast.style.display = "block";
    setTimeout(() => toast.remove(), 3000);
}

async function loadSummary() {
    const res = await fetch("/allocation-summary");
    const data = await res.json();

    document.getElementById("dashboard-cards").innerHTML = `
        <div class="card"><h3>Total Students</h3><p>${data.total_students}</p></div>
        <div class="card"><h3>Allocated</h3><p>${data.allocated}</p></div>
        <div class="card"><h3>Unallocated</h3><p>${data.unallocated}</p></div>
        <div class="card"><h3>Vacancy</h3><p>${data.total_vacancy}</p></div>
    `;
}

async function addStudent() {
    const res = await fetch("/students", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            name: name.value,
            register_number: reg.value,
            year: year.value,
            department: dept.value
        })
    });

    const data = await res.json();

    if (res.ok) {
        showToast("Student added successfully");
        loadSummary();
    } else {
        showToast(data.error, false);
    }
}

async function runAllocation() {
    const res = await fetch("/allocate", {method: "POST"});
    const data = await res.json();
    showToast(data.message);
    loadSummary();
}

window.onload = loadSummary;
// ================= WAITLIST =================

async function loadWaitlist(){

const res = await fetch("/waitlist");
const data = await res.json();

const table = document.querySelector("#waitlistTable tbody");

table.innerHTML="";

data.forEach(student=>{

const row = `
<tr>
<td>${student.name}</td>
<td>${student.year}</td>
<td>${student.department}</td>
</tr>
`;

table.innerHTML += row;

});

}



// ================= ROOM SWAP =================

async function swapRooms(){

const s1 = document.getElementById("student1").value;
const s2 = document.getElementById("student2").value;

const res = await fetch("/swap-room",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({
student1:parseInt(s1),
student2:parseInt(s2)
})

});

const data = await res.json();

document.getElementById("swapResult").innerText = data.message;

}



// ================= ANALYTICS =================

async function loadAnalytics(){

const res = await fetch("/analytics");

const data = await res.json();

document.getElementById("occupancy").innerText =
data.occupancy_rate + "%";

const list = document.getElementById("deptStats");

list.innerHTML="";

for(let dept in data.department_distribution){

const li = document.createElement("li");

li.textContent =
dept + " : " + data.department_distribution[dept];

list.appendChild(li);

}

}
async function swapRooms(){

const s1 = document.getElementById("student1").value;
const s2 = document.getElementById("student2").value;

const res = await fetch("/swap-room",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
student1:parseInt(s1),
student2:parseInt(s2)
})
});

const data = await res.json();

document.getElementById("swapResult").innerText = data.message;

}
async function loadAnalytics(){

const res = await fetch("/analytics");

const data = await res.json();

document.getElementById("occupancy").innerText =
data.occupancy_rate + "%";

const list = document.getElementById("deptStats");

list.innerHTML="";

for(let dept in data.department_distribution){

const li = document.createElement("li");

li.textContent =
dept + " : " + data.department_distribution[dept];

list.appendChild(li);

}

}