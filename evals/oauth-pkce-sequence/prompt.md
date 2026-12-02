---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebSearch, WebFetch]
---

draw a sequence diagram of the OAuth 2.0 authorization code flow with PKCE: user -> app -> auth server (GET /authorize?response_type=code&code_challenge=...&code_challenge_method=S256), redirect back with ?code=...&state=..., then token exchange (POST /token; grant_type=authorization_code; code_verifier=...). include the error cases (state mismatch, invalid code_verifier) & what happens at the end of the session
