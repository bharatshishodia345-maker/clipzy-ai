const API = "http://127.0.0.1:8000";

document.getElementById("loginBtn").onclick = async () => {

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();

    if (!username || !password) {
        alert("Please enter username and password.");
        return;
    }

    try {

        const response = await fetch(
            API + "/api/accounts/login/",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    username,
                    password
                })
            }
        );

        const data = await response.json();

        console.log(data);

        if (data.success) {

            localStorage.setItem("access", data.data.access);
            localStorage.setItem("refresh", data.data.refresh);
            localStorage.setItem("username", data.data.username);

            window.location.href = "dashboard.html";

        } else {

            alert(data.message || "Invalid Credentials");

        }

    } catch (err) {

        console.error(err);
        alert("Server Error");

    }

};