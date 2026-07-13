import API from "./api.js";
import token from "./auth.js";

export async function openVideoModal(id){

    const response = await fetch(

        API + "/api/videos/" + id + "/",

        {
            headers:{
                Authorization:"Bearer " + token
            }
        }

    );

    const video = await response.json();

    document.getElementById("modalTitle").innerText = video.title;

    document.getElementById("modalStatus").innerText = video.status;

    document.getElementById("modalTranscript").innerText = video.transcript;

    document.getElementById("modalThumbnail").src =
        API + video.thumbnail;

    document.getElementById("videoModal").style.display="block";

}

document.getElementById("closeModal").onclick=function(){

    document.getElementById("videoModal").style.display="none";

}