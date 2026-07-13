const API = "http://127.0.0.1:8000/api";

const token = localStorage.getItem("access");

if (!token) {

    window.location.href = "login.html";

}

document
.getElementById("uploadForm")
.addEventListener("submit", uploadVideo);

async function uploadVideo(e){

    e.preventDefault();

    const title =
    document.getElementById("title").value;

    const file =
    document.getElementById("video").files[0];

    const formData = new FormData();

    formData.append("title", title);

    formData.append("original_video", file);

    const response = await fetch(

        API + "/videos/upload/",

        {

            method:"POST",

            headers:{

                Authorization:"Bearer " + token

            },

            body:formData

        }

    );

    const data = await response.json();

    const msg =
    document.getElementById("message");

    if(data.success){

        msg.innerHTML =

        `<div class="alert alert-success">

        Upload Successful

        </div>`;

        // Automatically Open Processing Page

        setTimeout(()=>{

            window.location.href =

            `video-details.html?id=${data.data.id}`;

        },1000);

    }

    else{

        msg.innerHTML =

        `<div class="alert alert-danger">

        Upload Failed

        </div>`;

    }

}

