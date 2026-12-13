import test from "node:test";
import assert from "node:assert/strict";
import { evaluatePolicy } from "../src/policy-engine.mjs";

const now = new Date("2026-12-12T12:00:00.000Z");
const base = {
  requestId: "req-001",
  principalId: "user-1",
  integrationId: "serpstat-demo",
  toolName: "keyword_overview",
  operation: "query",
  risk: "read",
  grants: [{
    effect: "allow",
    principalId: "user-1",
    integrationId: "serpstat-demo",
    toolName: "keyword_overview",
    operation: "query",
    expiresAt: "2026-12-13T12:00:00.000Z"
  }],
  approvals: []
};

test("allows an exact, unexpired read grant", () => {
  assert.equal(evaluatePolicy(base, now).decision, "allow");
});

test("denies when no exact grant exists", () => {
  const result = evaluatePolicy({ ...base, toolName: "other_tool" }, now);
  assert.equal(result.decision, "deny");
  assert.equal(result.reason, "no_matching_unexpired_grant");
});

test("denies expired grants", () => {
  const grants = base.grants.map(grant => ({ ...grant, expiresAt: "2026-12-11T12:00:00.000Z" }));
  assert.equal(evaluatePolicy({ ...base, grants }, now).decision, "deny");
});

test("denies unknown risk levels", () => {
  assert.equal(evaluatePolicy({ ...base, risk: "admin" }, now).reason, "unknown_risk_level");
});

test("requires independent approval for writes", () => {
  const result = evaluatePolicy({ ...base, risk: "write" }, now);
  assert.equal(result.decision, "deny");
  assert.equal(result.reason, "independent_approval_required");
});

test("allows write only with request-bound independent approval", () => {
  const approvals = [{
    requestId: "req-001",
    status: "approved",
    approverId: "reviewer-1",
    expiresAt: "2026-12-12T13:00:00.000Z"
  }];
  assert.equal(evaluatePolicy({ ...base, risk: "write", approvals }, now).decision, "allow");
});

test("requires two distinct independent approvers for destructive actions", () => {
  const oneApproval = [{
    requestId: "req-001", status: "approved", approverId: "reviewer-1",
    expiresAt: "2026-12-12T13:00:00.000Z"
  }];
  assert.equal(evaluatePolicy({ ...base, risk: "destructive", approvals: oneApproval }, now).reason,
    "two_independent_approvals_required");
  const twoApprovals = [
    ...oneApproval,
    { requestId: "req-001", status: "approved", approverId: "reviewer-2",
      expiresAt: "2026-12-12T13:00:00.000Z" }
  ];
  assert.equal(evaluatePolicy({ ...base, risk: "destructive", approvals: twoApprovals }, now).decision, "allow");
});

test("does not accept requester as approver or approvals for another request", () => {
  const approvals = [
    { requestId: "req-001", status: "approved", approverId: "user-1", expiresAt: "2026-12-12T13:00:00.000Z" },
    { requestId: "req-other", status: "approved", approverId: "reviewer-2", expiresAt: "2026-12-12T13:00:00.000Z" }
  ];
  assert.equal(evaluatePolicy({ ...base, risk: "destructive", approvals }, now).decision, "deny");
});

test("fails closed on malformed input", () => {
  assert.equal(evaluatePolicy(null, now).reason, "invalid_request");
  assert.equal(evaluatePolicy({ ...base, grants: "all" }, now).reason, "invalid_policy_input");
});
