"use strict";

const returnRule = "Customers can return unopened items within 30 days of delivery.";
const refundRule = "Refunds go back to the original payment method.";
const examplePolicy = [returnRule, refundRule].join("\n");
const exampleAnswers = {
  mixed: refundRule + " Return shipping is free.",
  supported: returnRule,
  unsupported: "Customers can return opened items within 30 days of delivery.",
};

// Use the same statement boundaries and comparison rules as checker.py.
const listMarker = String.raw`(?:[-*•]|\d+[.)])[ \t]+`;
const blockBreak = new RegExp(String.raw`\n(?:[ \t]*\n|(?=[ \t]*${listMarker}))`);
const listPrefix = new RegExp("^" + listMarker);
const sentenceBreak = /(?<=[.!?])(?<!\b[A-Za-z]\.[A-Za-z]\.)\s+/;

function statements(text) {
  return text.replace(/\r\n?/g, "\n").split(blockBreak).flatMap((block) =>
    block.trim().replace(listPrefix, "").split(sentenceBreak)
      .map((sentence) => sentence.trim()).filter(Boolean),
  );
}

function comparisonKey(statement) {
  return statement.replace(/\s+/g, " ").replace(/\.$/, "");
}

function check(reference, answer) {
  const policyStatements = new Map();
  for (const statement of statements(reference)) {
    const key = comparisonKey(statement);
    if (!policyStatements.has(key)) policyStatements.set(key, statement);
  }
  return statements(answer).map((claim) => {
    const evidence = policyStatements.get(comparisonKey(claim)) ?? null;
    return { claim, status: evidence === null ? "unsupported" : "supported", evidence };
  });
}

const example = document.getElementById("example");
const policy = document.getElementById("policy");
const answer = document.getElementById("answer");
const summary = document.getElementById("summary");
const verdicts = document.getElementById("verdicts");

function renderResults() {
  const results = check(policy.value, answer.value);
  verdicts.replaceChildren();

  let supported = 0;
  for (const result of results) {
    const item = document.createElement("li");
    const status = document.createElement("span");
    const claim = document.createElement("p");
    status.className = "status " + result.status;
    status.textContent = result.status === "supported" ? "Supported" : "Unsupported";
    claim.className = "claim";
    claim.textContent = result.claim;
    item.append(status, claim);

    if (result.evidence !== null) {
      supported += 1;
      const evidence = document.createElement("p");
      evidence.className = "evidence";
      evidence.textContent = "Policy wording: " + result.evidence;
      item.append(evidence);
    }
    verdicts.append(item);
  }
  summary.textContent = results.length
    ? `${supported} supported · ${results.length - supported} unsupported`
    : "Enter an answer to check.";
}

function loadExample() {
  policy.value = examplePolicy;
  answer.value = exampleAnswers[example.value];
  renderResults();
}

example.addEventListener("change", loadExample);
for (const field of [policy, answer]) {
  field.addEventListener("input", () => {
    example.value = "custom";
    verdicts.replaceChildren();
    summary.textContent = "Text changed. Check the answer to see updated results.";
  });
}
document.getElementById("check").addEventListener("click", renderResults);
loadExample();
