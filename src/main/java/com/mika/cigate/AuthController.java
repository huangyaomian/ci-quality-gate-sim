package com.mika.cigate;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

@RestController
public class AuthController {
    private final Map<String,String> users = new ConcurrentHashMap<>();
    @Value("${app.version}") String version;
    @Value("${app.login-bug}") boolean loginBug;

    private String hash(String u, String p) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-256").digest((u+":"+p).getBytes(StandardCharsets.UTF_8));
        return Base64.getEncoder().encodeToString(d);
    }
    @GetMapping(value="/", produces=MediaType.TEXT_HTML_VALUE)
    public String home(HttpSession s) {
        Object u = s.getAttribute("user");
        if (u != null) return "<h1>ci-quality-gate-sim " + version + "</h1><p>你好，" + u + "，登录成功。</p><a href=\"/logout\">退出登录</a>";
        return "<h1>ci-quality-gate-sim " + version + "</h1>"
          + "<form method=\"post\" action=\"/login\"><input name=\"username\" placeholder=\"用户名\">"
          + "<input name=\"password\" type=\"password\" placeholder=\"密码\">"
          + "<button>登录</button></form>"
          + "<form method=\"post\" action=\"/register\"><input name=\"username\" placeholder=\"用户名\">"
          + "<input name=\"password\" type=\"password\" placeholder=\"密码\">"
          + "<button>注册</button></form>";
    }
    @PostMapping("/register")
    public ResponseEntity<String> register(@RequestParam String username, @RequestParam String password) throws Exception {
        if (users.putIfAbsent(username, hash(username,password)) != null)
            return ResponseEntity.status(409).body("用户名已存在");
        return ResponseEntity.ok("注册成功，请登录");
    }
    @PostMapping("/login")
    public ResponseEntity<String> login(@RequestParam String username, @RequestParam String password, HttpSession s) throws Exception {
        boolean ok = !loginBug && hash(username,password).equals(users.get(username));
        if (!ok) return ResponseEntity.status(401).body("用户名或密码错误");
        s.setAttribute("user", username);
        return ResponseEntity.ok("登录成功，欢迎 " + username);
    }
    @GetMapping("/logout")
    public ResponseEntity<String> logout(HttpSession s) { s.invalidate(); return ResponseEntity.ok("已退出"); }
}
