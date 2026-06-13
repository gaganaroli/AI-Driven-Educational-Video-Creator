const express = require("express");
const path = require("path");
const sqlite3 = require("sqlite3").verbose();
const bodyParser = require("body-parser");
const session = require("express-session");
const bcrypt = require("bcryptjs");

const app = express();
const PORT = 3000;

// ================= DB =================
const db = new sqlite3.Database("./users.db");

db.run(`
  CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
  )
`);

// ================= Middleware =================
app.use(bodyParser.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, "public")));

app.use(
  session({
    secret: "eduvid_secret_9921",
    resave: false,
    saveUninitialized: true,
    cookie: { secure: false, maxAge: 24 * 60 * 60 * 1000 } // 24 hours
  })
);

// Auth Middleware
function protect(req, res, next) {
  if (!req.session.user) return res.redirect("/login");
  next();
}

// ================= ROUTES =================

// LANDING PAGE (New)
app.get("/", (req, res) => {
  if (req.session.user) return res.redirect("/dashboard");
  res.sendFile(path.join(__dirname, "views", "landing.html"));
});

// LOGIN PAGE
app.get("/login", (req, res) => {
  if (req.session.user) return res.redirect("/dashboard");
  res.sendFile(path.join(__dirname, "views", "login.html"));
});

// REGISTER PAGE
app.get("/register", (req, res) => {
  res.sendFile(path.join(__dirname, "views", "register.html"));
});

// REGISTER POST (Updated with Bcrypt)
app.post("/register", async (req, res) => {
  const { username, password } = req.body;
  
  try {
    const hashedPassword = await bcrypt.hash(password, 10);
    db.run(
      `INSERT INTO users(username,password) VALUES(?,?)`,
      [username, hashedPassword],
      (err) => {
        if (err) return res.status(400).send("User already exists or database error");
        res.redirect("/login");
      }
    );
  } catch (e) {
    res.status(500).send("Error creating user");
  }
});

// LOGIN POST (Updated with Bcrypt)
app.post("/login", (req, res) => {
  const { username, password } = req.body;

  db.get(
    `SELECT * FROM users WHERE username=?`,
    [username],
    async (err, user) => {
      if (err || !user) return res.send("Invalid Credentials");
      
      const isValid = await bcrypt.compare(password, user.password);
      if (!isValid) return res.send("Invalid Credentials");
      
      req.session.user = { id: user.id, username: user.username };
      res.redirect("/dashboard");
    }
  );
});

// DASHBOARD
app.get("/dashboard", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "dashboard.html"));
});

// UPLOAD
app.get("/upload", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "upload.html"));
});

// HISTORY
app.get("/history", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "history.html"));
});

// VIDEO PAGE
app.get("/video", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "video.html"));
});

// FEEDBACK
app.get("/feedback", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "feedback.html"));
});

// ABOUT
app.get("/about", protect, (req, res) => {
  res.sendFile(path.join(__dirname, "views", "about.html"));
});

// LOGOUT
app.get("/logout", (req, res) => {
  req.session.destroy();
  res.redirect("/");
});

app.listen(PORT, () => {
  console.log(`EduVid UI running at http://localhost:${PORT}`);
});

