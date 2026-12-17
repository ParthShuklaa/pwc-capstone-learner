// MERN bridge · Express owns login, RBAC and the audit log. Python only runs the agent.
// Drop this router into your Express app:   app.use("/api/runs", require("./express_approvals"));
// Run standalone for a quick check:          node express_approvals.js   (needs the agent on :8001)
//
// Your app already has:  JWT middleware that sets req.user = { id, role }  and a MongoDB connection.
// Here they are stubbed so the file runs on its own.
const express = require("express");

const AGENT_URL = process.env.AGENT_URL || "http://localhost:8001"; // CHANGE: your agent service URL
const APPROVER_ROLES = new Set(["manager"]);                         // CHANGE: same list as the Python side

// ---- stubs: replace with your real middleware and Mongo collection ----
const fakeAuth = (req, _res, next) => {         // your verifyJwt middleware
  req.user = { id: req.header("x-user") || "asha", role: req.header("x-role") || "analyst" };
  next();
};
const auditCollection = { insertOne: async (doc) => console.log("[audit]", JSON.stringify(doc)) }; // db.collection("audit")

const requireRole = (roles) => (req, res, next) =>
  roles.has(req.user.role) ? next() : res.status(403).json({ error: `role '${req.user.role}' cannot do this` });

const audit = (req, event, extra = {}) =>
  auditCollection.insertOne({ at: new Date(), event, userId: req.user.id, role: req.user.role, ...extra });

const router = express.Router();
router.use(express.json(), fakeAuth);

// POST /api/runs  -> agent POST /runs   (the JWT stays here; the agent gets user_id and role only)
router.post("/", async (req, res) => {
  const r = await fetch(`${AGENT_URL}/runs`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ question: req.body.question, user_id: req.user.id, role: req.user.role }),
  });
  const run = await r.json();
  await audit(req, "run_created", { runId: run.run_id });
  res.status(r.status).json(run);
});

// GET /api/runs/:id/stream  -> pipe the agent's server-sent events straight to React (EventSource)
router.get("/:id/stream", async (req, res) => {
  const r = await fetch(`${AGENT_URL}/runs/${req.params.id}/stream`);
  res.writeHead(r.status, { "content-type": "text/event-stream", "cache-control": "no-cache" });
  for await (const chunk of r.body) res.write(chunk);
  res.end();
});

// POST /api/runs/:id/approve  -> RBAC check #1 here, then the agent checks again (#2)
router.post("/:id/approve", requireRole(APPROVER_ROLES), async (req, res) => {
  const r = await fetch(`${AGENT_URL}/runs/${req.params.id}/approve`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ decision: req.body.decision, approver: req.user.id, role: req.user.role, note: req.body.note || "" }),
  });
  await audit(req, "approval_decision", { runId: req.params.id, decision: req.body.decision, status: r.status });
  res.status(r.status).json(await r.json());
});

// GET /api/runs/:id/trace  -> for the React trace view
router.get("/:id/trace", async (req, res) => {
  const r = await fetch(`${AGENT_URL}/runs/${req.params.id}/trace`);
  res.status(r.status).json(await r.json());
});

module.exports = router;

if (require.main === module) {
  const app = express();
  app.use("/api/runs", router);
  app.listen(4000, () => console.log("Express bridge on http://localhost:4000/api/runs"));
}
