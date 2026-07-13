const API = "http://127.0.0.1:8000/api";

const token = localStorage.getItem("access");

const params = new URLSearchParams(window.location.search);

const videoId = params.get("id");

let currentVideo = null;

console.log("Video ID =", videoId);

if (!videoId) {
    alert("Video ID Missing");
    throw new Error("Video ID Missing");
}

// Start Loading
loadVideo();

// Auto Refresh Every 2 Seconds
setInterval(loadVideo, 2000);

// =====================================
// Load Video Details
// =====================================

async function loadVideo() {

    try {

        const response = await fetch(

            `${API}/videos/${videoId}/`,

            {

                headers: {

                    Authorization: "Bearer " + token

                }

            }
            

        );
        

        if (!response.ok) {

            console.log("Video Not Found");

            return;

        }

        const video = await response.json();

        currentVideo = video;
    

        // -----------------------------
        // Title
        // -----------------------------

        document.getElementById("videoTitle").innerText =
            video.title;
            
    
        // -----------------------------
        // Status Badge
        // -----------------------------

        const badge =
            document.getElementById("videoStatus");

        badge.className = "badge";

        badge.innerText = video.status;

        if (video.status === "UPLOADED") {

            badge.classList.add("bg-secondary");

        }

        else if (video.status === "COMPLETED") {

            badge.classList.add("bg-success");

        }

        else if (video.status === "FAILED") {

            badge.classList.add("bg-danger");

        }

        else {

            badge.classList.add("bg-info");

        }  

            
               
            

            

        // -----------------------------
        // Thumbnail
        // -----------------------------

        if (video.thumbnail) {

            document.getElementById("thumbnail").src =
                "http://127.0.0.1:8000" +
                video.thumbnail;

            document.getElementById("thumbnail").style.display =
                "block";

        }
        // =====================================
        // Processing Screen
        // =====================================

        if (
            video.status !== "COMPLETED" &&
            video.status !== "FAILED"
        ) {

            document.getElementById("processingBox").style.display =
                "block";

            document.getElementById("completedBox").style.display =
                "none";

            const progressBar =
                document.getElementById("progressBar");

            if (progressBar) {
                progressBar.style.width =
                    video.progress + "%";
                progressBar.innerText =
                    video.progress + "%";
            }

            const processingStage = document.getElementById("processingStage");
            if (processingStage && video.processing_stage) {
                processingStage.innerText = video.processing_stage;
            }

            return;

        }

        // =====================================
        // Processing Finished
        // =====================================

        document.getElementById("processingBox").style.display =
            "none";

        document.getElementById("completedBox").style.display =
            "block";

        const progressBar =
            document.getElementById("progressBar");

        if (progressBar) {

            progressBar.style.width = "100%";

            progressBar.innerText = "100%";

        }

        // =====================================
        // Transcript
        // =====================================

        document.getElementById("transcript").innerText =

            video.transcript ||

            "Transcript Not Available";

        // =====================================
        // Generated Clips
        // =====================================

        const clipsContainer =
            document.getElementById("clipsContainer");

        clipsContainer.innerHTML = "";

        if (
            video.clips &&
            video.clips.length > 0
        ) {
            video.clips.forEach(
                (clip, index) => {
                    clipsContainer.innerHTML += `

<div class="col-md-4 mb-3">

<div class="card shadow">

<div class="card-body">

<h5>

🎬 Clip ${index + 1}

</h5>

<p>

${clip.start}s - ${clip.end}s

</p>

<button

class="btn btn-success w-100"

onclick="downloadClip(${video.id},${index + 1})">

⬇ Download

</button>

</div>

</div>

</div>

`;
                }
            );
        }

    }

    catch (err) {

        console.log(err);

    }

}
// =====================================
// Download Single Clip
// =====================================

async function downloadClip(videoId, clipNumber) {

    window.open(

        `${API}/videos/download/${videoId}/${clipNumber}/`,

        "_blank"

    );

}

// =====================================
// Cleanup Project
// =====================================

async function cleanup(videoId) {

    try {

        await fetch(

            `${API}/videos/cleanup/${videoId}/`,

            {

                method: "DELETE",

                headers: {

                    Authorization: "Bearer " + token

                }

            }

        );

    }

    catch (err) {

        console.log(err);

    }

}

// =====================================
// Download All Clips
// =====================================

const downloadBtn =
    document.getElementById("downloadAllBtn");

if (downloadBtn) {

    downloadBtn.onclick = async function () {

        if (!currentVideo) {

            return;

        }

        if (
            !currentVideo.clips ||
            currentVideo.clips.length === 0
        ) {

            alert("No Clips Found");

            return;

        }

        // Download One By One

        for (
            let i = 0;
            i < currentVideo.clips.length;
            i++
        ) {
            async function downloadClip(videoId, clipNumber) {

                const response = await fetch(

                    `${API}/videos/download/${videoId}/${clipNumber}/`,

                    {
                        headers: {
                            Authorization: "Bearer " + token
                        }
                    }

                );

                if (!response.ok) {

                    alert("Download Failed");

                    return;

                }

                const blob = await response.blob();

                const url = window.URL.createObjectURL(blob);

                const a = document.createElement("a");

                a.href = url;

                a.download = `clip_${clipNumber}.mp4`;

                document.body.appendChild(a);

                a.click();

                a.remove();

                window.URL.revokeObjectURL(url);

            }

            await new Promise(resolve =>

                setTimeout(resolve, 1200)

            );

        }

        alert("Downloading Started...");

        // Wait Few Seconds

        setTimeout(async () => {

            await cleanup(currentVideo.id);

            alert("Project Deleted Successfully");

            window.location.href = "dashboard.html";

        }, 5000);

    };

}
// =====================================
// Final Auto Refresh & UI Update
// =====================================

// Stop Refresh After Completion

let refreshTimer = setInterval(async () => {

    if (!currentVideo) return;

    if (

        currentVideo.status === "COMPLETED" ||

        currentVideo.status === "FAILED"

    ) {

        clearInterval(refreshTimer);

        return;

    }

    await loadVideo();

}, 2000);


// =====================================
// Failed Status
// =====================================

function showFailedMessage() {

    document.getElementById("processingBox").innerHTML = `

        <div class="text-center">

            <h2 class="text-danger">

                ❌ Video Processing Failed

            </h2>

            <p>

                Something went wrong while processing the video.

            </p>

            <a

                href="dashboard.html"

                class="btn btn-primary">

                Back To Dashboard

            </a>

        </div>

    `;

}


// =====================================
// Loading Animation
// =====================================

function showLoading(text = "Loading...") {

    const box = document.getElementById("processingBox");

    if (!box) return;

    box.style.display = "block";

    box.innerHTML = `

<div class="text-center">

<div

class="spinner-border text-primary"

style="width:4rem;height:4rem;">

</div>

<h3 class="mt-3">

${text}

</h3>

</div>

`;

}


// =====================================
// Helper Functions
// =====================================

function formatSeconds(sec) {

    const minutes = Math.floor(sec / 60);

    const seconds = Math.floor(sec % 60);

    return minutes + "m " + seconds + "s";

}


// =====================================
// Console Message
// =====================================

console.log("AI Video Automation Ready 🚀");