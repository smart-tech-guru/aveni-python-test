# Case Readiness System

**Time limit:** 1 hour

## Goal
Build a **Python service** that tracks artifacts for cases and determines when a case is ready for review based on **tenant-specific rules**.

---

## Scenario

You are building a **case management system** used by multiple tenants.

Each tenant defines rules that determine when a case has collected enough artifacts to be reviewed.

Artifacts can be one of three types:

- `call`
- `document`
- `email`

### Examples

- **Tenant A:** a case is ready when it has **2 calls AND 1 document**
- **Tenant B:** a case is ready when it has **1 call OR 2 emails**

When a case becomes ready, the system should **notify the tenant via a webhook**.

For the purposes of this exercise, it is perfectly acceptable to **simulate this by logging the notification** instead of setting up a mock tenant client.

---

## Requirements

Build a **REST API** that allows the following:

- Create a tenant
- Configure readiness rules
- Configure a webhook
- Create a case
- Add an artifact to a case

---

## Notes

- Use **in-memory storage**
- Focus on **correctness over completeness**
- Structure your code **clearly**
- Add comments where you would **improve or extend the system with more time**
- Don't spend time implementing authentication — assume **tenant context is provided as a header**

---

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
./start.sh
```

The server will be available at http://localhost:3000/health

Feel free to use poetry, uv, or your preferred dependency manager instead of pip.

---

# AI Usage Guidelines

Although engineers at Aveni are expected to use AI code assistants extensively, this challenge is designed to assess **your** problem-solving and programming abilities.

You should complete the implementation **yourself**. It is acceptable to consult documentation or use AI tools to **refresh your memory**. However, **AI tools should not be used to generate the complete solution for you**.

If you use AI during the exercise, include a short **README** explaining:

### Why you used AI
Describe the specific issue you were trying to solve.

Example:
> “Checking the configuration syntax for Python's standard `logging` library.”

### Your prompts
Include the **prompts or questions** you asked.

### AI-generated output
Quote or reference **any code the AI produced** that influenced your solution.

Submissions that contain **AI-generated code without appropriate disclosure may be rejected**.

**Excessive reliance on AI to generate the solution will also result in a failed submission.**
