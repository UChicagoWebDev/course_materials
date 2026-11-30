function SignupAndLogin() {
  const [username, setUsername] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [message, setMessage] = React.useState("");

  function post(path) {
    return fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: username, password: password }),
    });
  }

  function signup() {
    post("/api/signup").then((response) => {
      if (response.status == 201) {
        setMessage("Created user " + username);
      } else if (response.status == 409) {
        setMessage("A user named " + username + " already exists");
      } else {
        setMessage("Something went wrong (" + response.status + ")");
      }
    });
  }

  function login() {
    post("/api/login").then((response) => {
      if (response.status == 200) {
        setMessage("Logged in as " + username);
      } else {
        setMessage("Incorrect username or password");
      }
    });
  }

  return (
    <div className="signup">
      <h1>Signup and Login</h1>
      <div className="signup_form">
        <label htmlFor="username">Username</label>
        <input id="username" value={username}
          onChange={(e) => setUsername(e.target.value)} />
        <label htmlFor="password">Password</label>
        <input id="password" type="password" value={password}
          onChange={(e) => setPassword(e.target.value)} />
        <button className="form_button" onClick={signup}>Signup</button>
        <button className="form_button" onClick={login}>Login</button>
      </div>
      <p className="message">{message}</p>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<SignupAndLogin />);
