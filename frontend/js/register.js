const API="http://127.0.0.1:8000";

document.getElementById("registerBtn").onclick=async()=>{

const username=document.getElementById("username").value;

const email=document.getElementById("email").value;

const password=document.getElementById("password").value;

const response=await fetch(

API+"/api/register/",

{

method:"POST",

headers:{

"Content-Type":"application/json"

},

body:JSON.stringify({

username,

email,

password

})

}

);

if(response.ok){

alert("Registration Successful");

window.location="login.html";

}else{

alert("Registration Failed");

}

}