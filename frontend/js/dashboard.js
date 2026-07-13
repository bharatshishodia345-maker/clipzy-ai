const API = "http://127.0.0.1:8000/api";

const token = localStorage.getItem("access");

if (!token) {
    window.location.href = "login.html";
}

document.getElementById("username").innerHTML =
    `<b>${localStorage.getItem("username")}</b>`;

// Logout
document.getElementById("logoutBtn").addEventListener("click", () => {

    localStorage.clear();

    window.location.href = "login.html";

});

loadCurrentJob();

async function loadCurrentJob() {

    try {

        const response = await fetch(
            API + "/videos/my-videos/",
            {
                headers: {
                    Authorization: "Bearer " + token
                }
            }
        );

        const videos = await response.json();

        const box = document.getElementById("currentVideo");

        if (!videos.length) {

            box.className = "alert alert-secondary";
            box.innerHTML = "No Active Job";

            return;

        }

        // Latest video
        const latest = videos[0];

        if (
            latest.status === "PROCESSING" ||
            latest.status === "UPLOADED"
        ) {

            box.className = "alert alert-warning";

            box.innerHTML = `
                <h5>${latest.title}</h5>

                <p>Status :
                    <b>${latest.status}</b>
                </p>

                <a
                    href="video-details.html?id=${latest.id}"
                    class="btn btn-primary">

                    Continue

                </a>
            `;

        }

        else if (latest.status === "COMPLETED") {

            box.className = "alert alert-success";

            box.innerHTML = `
                <h5>${latest.title}</h5>

                <p>
                    Processing Completed
                </p>

                <a
                    href="video-details.html?id=${latest.id}"
                    class="btn btn-success">

                    Open Result

                </a>
            `;

        }

        else {

            box.innerHTML = "No Active Job";

        }

    }

    catch (err) {

        console.log(err);

    }

}