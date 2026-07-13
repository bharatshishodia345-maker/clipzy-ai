const API = "http://127.0.0.1:8000/api";

document
.getElementById("loginForm")
.addEventListener("submit", loginUser);

async function loginUser(e){

e.preventDefault();

const username =
document.getElementById("username").value;

const password =
document.getElementById("password").value;

const response =
await fetch(API+"/accounts/login/",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

username,
password

})

});

const data=await response.json();

const msg=document.getElementById("message");

if(data.success){

localStorage.setItem(

"access",

data.data.access

);
localStorage.setItem(

"username",

data.data.username

);

localStorage.setItem(

"refresh",

data.data.refresh

);

msg.innerHTML="<span class='text-success'>Login Successful</span>";

setTimeout(()=>{

window.location="dashboard.html";

},1000);

}

else{

msg.innerHTML="<span class='text-danger'>Invalid Credentials</span>";

}

}