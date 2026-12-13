const RISK_LEVELS = new Set(["read", "write", "destructive"]);

function isNonEmptyString(value) {
  return typeof value === "string" && value.trim().length > 0;
}

function isFutureTimestamp(value, nowMs) {
  if (!isNonEmptyString(value)) return false;
  const timestamp = Date.parse(value);
  return Number.isFinite(timestamp) && timestamp > nowMs;
}

function deny(reason, details = {}) {
  return Object.freeze({ decision: "deny", reason, ...details });
}

/**
 * Pure reference policy evaluator. It is not an identity provider or a complete
 * authorization server. The caller MUST supply principalId from a verified
 * authentication context and enforce this decision at the trusted execution
 * boundary immediately before calling the integration.
 *
 * Grants are exact-match capabilities; there are no wildcards or implicit roles.
 * Writes require one independent, request-bound approval. Destructive actions
 * require two distinct approvers, neither of whom may be the requester.
 */
export function evaluatePolicy(input, now = new Date()) {
  const nowMs = now instanceof Date ? now.getTime() : Date.parse(now);
  if (!Number.isFinite(nowMs)) return deny("invalid_evaluation_time");

  if (!input || typeof input !== "object") return deny("invalid_request");
  const { requestId, principalId, integrationId, toolName, operation, risk, grants, approvals = [] } = input;

  for (const [field, value] of Object.entries({
    requestId, principalId, integrationId, toolName, operation, risk
  })) {
    if (!isNonEmptyString(value)) return deny("invalid_request", { field });
  }

  if (!RISK_LEVELS.has(risk)) return deny("unknown_risk_level");
  if (!Array.isArray(grants) || !Array.isArray(approvals)) return deny("invalid_policy_input");

  const matchingGrant = grants.find(grant =>
    grant &&
    grant.effect === "allow" &&
    grant.principalId === principalId &&
    grant.integrationId === integrationId &&
    grant.toolName === toolName &&
    grant.operation === operation &&
    isFutureTimestamp(grant.expiresAt, nowMs)
  );

  if (!matchingGrant) return deny("no_matching_unexpired_grant");

  if (risk === "read") {
    return Object.freeze({ decision: "allow", reason: "read_grant_matched" });
  }

  const validApprovals = approvals.filter(approval =>
    approval &&
    approval.requestId === requestId &&
    approval.status === "approved" &&
    isNonEmptyString(approval.approverId) &&
    approval.approverId !== principalId &&
    isFutureTimestamp(approval.expiresAt, nowMs)
  );

  const distinctApprovers = [...new Set(validApprovals.map(item => item.approverId))];

  if (risk === "write") {
    if (distinctApprovers.length < 1) return deny("independent_approval_required");
    return Object.freeze({ decision: "allow", reason: "write_grant_and_approval_matched" });
  }

  if (distinctApprovers.length < 2) {
    return deny("two_independent_approvals_required");
  }

  return Object.freeze({ decision: "allow", reason: "destructive_grant_and_two_approvals_matched" });
}
