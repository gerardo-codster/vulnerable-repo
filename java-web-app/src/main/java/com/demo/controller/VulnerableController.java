package com.demo.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpServletRequest;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;
import java.util.Map;

@RestController
public class VulnerableController {

    // ── Hardcoded secrets (Secrets detection) ─────────────────────────
    private static final String AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE";
    private static final String AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";
    private static final String DB_PASSWORD = "SuperSecret123!";
    private static final String JWT_SECRET = "my-hardcoded-jwt-secret-key";
    private static final String STRIPE_KEY = "sk_live_4eC39HqLyjWDarjtT1zdp7dc";

    @Autowired
    private JdbcTemplate jdbc;

    // ── SAST: SQL Injection ───────────────────────────────────────────
    @GetMapping("/user")
    public List<Map<String, Object>> getUser(@RequestParam String id) {
        String query = "SELECT * FROM users WHERE id = " + id;
        return jdbc.queryForList(query);
    }

    @PostMapping("/login")
    public List<Map<String, Object>> login(@RequestParam String username,
                                            @RequestParam String password) {
        String query = "SELECT * FROM users WHERE username = '" + username
                     + "' AND password = '" + password + "'";
        return jdbc.queryForList(query);
    }

    // ── SAST: Reflected XSS ──────────────────────────────────────────
    @GetMapping("/search")
    @ResponseBody
    public String search(@RequestParam String q) {
        return "<h1>Results for: " + q + "</h1><p>No results found.</p>";
    }

    // ── SAST: Command Injection ───────────────────────────────────────
    @GetMapping("/ping")
    @ResponseBody
    public String ping(@RequestParam String host) throws Exception {
        Process proc = Runtime.getRuntime().exec("ping -c 1 " + host);
        BufferedReader reader = new BufferedReader(new InputStreamReader(proc.getInputStream()));
        StringBuilder output = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) {
            output.append(line).append("\n");
        }
        return "<pre>" + output + "</pre>";
    }

    // ── SAST: Path Traversal ─────────────────────────────────────────
    @GetMapping("/file")
    @ResponseBody
    public String readFile(@RequestParam String name) throws Exception {
        return new String(Files.readAllBytes(Paths.get("/tmp/uploads/" + name)));
    }

    // ── SAST: SSRF ───────────────────────────────────────────────────
    @GetMapping("/fetch")
    @ResponseBody
    public String fetchUrl(@RequestParam String url) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) new URL(url).openConnection();
        BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()));
        StringBuilder response = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) {
            response.append(line);
        }
        return response.toString();
    }

    // ── SAST: Insecure Deserialization ────────────────────────────────
    @PostMapping("/deserialize")
    @ResponseBody
    public String deserialize(@RequestBody byte[] data) throws Exception {
        ObjectInputStream ois = new ObjectInputStream(new ByteArrayInputStream(data));
        Object obj = ois.readObject();
        return obj.toString();
    }

    // ── DAST: Admin endpoints without authentication ──────────────────
    @GetMapping("/admin/users")
    public List<Map<String, Object>> adminListUsers() {
        return jdbc.queryForList("SELECT id, username, email, role FROM users");
    }

    @DeleteMapping("/admin/delete")
    public String adminDeleteAll() {
        jdbc.execute("DELETE FROM users");
        return "All users deleted";
    }

    // ── DAST: Debug/info leak ─────────────────────────────────────────
    @GetMapping("/debug")
    public Map<String, String> debug() {
        return Map.of(
            "db_password", DB_PASSWORD,
            "aws_key", AWS_SECRET_KEY,
            "jwt_secret", JWT_SECRET,
            "java_version", System.getProperty("java.version"),
            "os", System.getProperty("os.name")
        );
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok");
    }

    @GetMapping("/")
    @ResponseBody
    public String index() {
        return "<h1>Vulnerable Java App</h1>"
             + "<ul>"
             + "<li><a href='/search?q=test'>Search (XSS)</a></li>"
             + "<li><a href='/user?id=1'>Get User (SQLi)</a></li>"
             + "<li><a href='/ping?host=127.0.0.1'>Ping (CMDi)</a></li>"
             + "<li><a href='/fetch?url=http://example.com'>Fetch (SSRF)</a></li>"
             + "<li><a href='/admin/users'>Admin Users (No Auth)</a></li>"
             + "<li><a href='/debug'>Debug Info (Leak)</a></li>"
             + "</ul>";
    }
}
