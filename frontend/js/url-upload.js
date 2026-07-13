const API = "http://127.0.0.1:8000/api";

const token = localStorage.getItem("access");

if (!token) {

    window.location.href = "login.html";

}

document
    .getElementById("urlForm")
    .addEventListener("submit", uploadURL);

async function uploadURL(e) {

    e.preventDefault();

    const title =
        document.getElementById("title").value;

    const url =
        document.getElementById("url").value;

    const response = await fetch(

        API + "/videos/process-link/",

        {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                Authorization: "Bearer " + token

            },

            body: JSON.stringify({

                title,

                url

            })

        }

    );

    const data = await response.json();

    console.log("Backend Response =", data);

    if (response.ok) {

        // Different backend formats support
        const videoId =
            data.video_id ||
            data.id ||
            (data.data && data.data.id);

        if (!videoId) {
            alert("Backend ne Video ID return nahi ki.");

            console.log(data);

            return;
        }

        window.location.href =
            `video-details.html?id=${videoId}`;
    }

    else {
        const msg =
            document.getElementById("message");
        msg.innerHTML =

            `<div class="alert alert-danger">

        ${JSON.stringify(data)}

        </div>`;

    }

}