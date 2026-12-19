# Writing Antibodies Detection Rules

## Purpose

Follow this workflow when creating, modifying, or validating a product-detection
rule, and when reviewing or closing its issue or pull request. Read `AGENT.md`
for the repository contract and `documentation/sanity-check.md` for validator
usage.

Identify products and supported CPEs. This workflow does not establish CVEs or
vulnerability findings from product identification.

## 1. Always check for duplicates

Duplicate checks are mandatory for every rule-writing task. Before creating or
modifying a rule, opening an issue, or submitting a pull request, inspect the
current rules and search both open and closed issues and pull requests.
Repeat the check against the latest published state before publishing changes
or merging a pull request.

Compare the detection's meaning, not only its filename, title, or UUID. Check:

- product and vendor names, aliases, renamed products, and CPE identity tags;
- emitted tags and existing protocol-specific variants;
- queries and observed markers that already cover the same behavior;
- related issues and pull requests that already track the work, including
  closed work that may have delivered the detection or explained its rejection.

Extend an existing rule when it already represents the same detection, keeping
its UUID. Reuse an existing tracking issue or coordinate with the existing pull
request instead of opening a duplicate. Different filenames or UUIDs do not
make equivalent detections distinct.

A separate rule is appropriate only when it covers a distinct, evidenced gap.
Explain that gap, such as a different protocol requiring different tags, and
reference the related rule or work. If equivalence is uncertain, resolve the
ambiguity before publishing a new rule or opening another ticket.

Record the duplicate check in the issue or pull request: terms searched,
related rule files and issue/PR references, and the decision to reuse, extend,
or create distinct coverage. The validator's UUID check does not replace this
semantic duplicate review.

## 2. Obtain real evidence

Every rule must be tested against a real observation available through Plum,
Onyphe, or Modat. Without access to these services, collect an actual response
from a host. A real product running in a laboratory is an acceptable host.

Inspect the raw response and identify the exact marker supporting the rule.
A search engine's product label, a result count, a port number, a documentation
example, or a fabricated banner alone is not sufficient evidence.

Record the following in the issue or pull request:

- IP address or hostname, port, and transport;
- observation date and requested hostname/SNI when applicable;
- relevant response excerpt, with credentials and session values removed;
- the marker used and the identity it supports.

Keep excerpts minimal. Do not publish complete pages or unrelated host data.
Do not cite observation providers or signature sources in generated issues,
pull requests, or rule descriptions. Describe the technical evidence without source attribution.

## 3. Verify the proposed conditions

Write the exact proposed Plum query and check its conditions against the
observed response. Confirm that the required fields are available after Plum
ingestion. An HTML-body marker cannot be used as if it were an indexed title,
header, or banner when the collector does not expose it.

Every `OR` branch needs supporting evidence. Conditions combined with `AND`
must occur in the same relevant service observation; do not combine evidence
from unrelated ports, hosts, or collection times to manufacture a match.

Prefer exact matching, then prefix matching, then substring matching when
those semantics support the intended detection. Do not rely on port numbers,
arbitrary hostnames, generic error pages, or computed tags to establish a
product identity.

Distinguish a software component from the application or device using it.
For example, an OpenSSH banner identifies OpenSSH, not a router manufacturer
or hardware model.

If the needed marker is not collected, document the collection dependency in
the ticket. Do not introduce an unsupported query field or activate a rule
whose input is unavailable.

## 4. Review false positives

A nearby negative example is optional. It is recommended for generic, shared,
or substring-based signatures and for changes that broaden an existing rule.
Its absence does not block a rule that otherwise meets the requirements.

Any identified false positive must be resolved before activation. Record the
ambiguous marker and the correction, or leave the ticket open if the ambiguity
cannot be resolved.

## 5. Assign tags and CPEs conservatively

Assign only identities supported by the evidence. A product marker does not
prove that the advertised installation is authentic or vulnerable.

Include a CPE when the product mapping is established. Specify a version,
edition, or hardware model only when the observation identifies it. Do not
apply one model's CPE to an entire product family, or an application's CPE to
a shared library. Leave unresolved mappings unset and explain what is missing.

### CPE identity tag format

Use `cpe:/<part>:<vendor>:<product>` in the YAML `tags` list. The part is one of:

- `a`: application;
- `h`: hardware;
- `o`: operating system.

Store lowercase identifiers, with colon separators and a slash before the part. Preserve
established vendor and product identifiers, including underscores or hyphens.
Keep the `cpe:/` URI-style prefix. Do not store the `2.3` binding prefix, version or edition fields,
or wildcard placeholders in this identity tag.

Example:

```yaml
tags:
- cpe:/a:openbsd:openssh
```

The corresponding Plum search is:

```text
tag:cpe:/a:openbsd:openssh
```

The leading `tag:` belongs to the search syntax, not the YAML value. This is a
compact product-identity tag, not a complete serialized CPE 2.3 name. Retain any
observed version or edition in the evidence; this tag does not encode it.

A rule may emit multiple CPE identity tags when each identity is independently
supported. Do not infer a hardware or operating-system CPE from an application
banner alone. If a mapping is only proposed, document it as a candidate in the
issue or pull request rather than emitting an unvalidated tag.

Do not infer CVEs or add vulnerability tags from product identification alone.
Existing rules explicitly intended to detect vulnerabilities require their
own evidence and are outside this product-identification workflow.

## 6. Follow the YAML contract

Follow the current schema, query syntax, and tag conventions in `AGENT.md`.
Use a unique UUID for a new rule and retain the UUID of an existing rule when
updating it. Every modification to a rule must update its `version` to a fresh
UTC timestamp in `YYYYMMDDTHHMMSSZ` format, strictly newer than its previous
value. This includes references, metadata, comments, and formatting changes.
Never leave the previous timestamp unchanged, even for a minor edit. Set a
current UTC `version` for every new rule as well. Keep rule content and
explanatory text in English.

Changing a query requires validating the new query; previous evidence is
reusable only if it still supports the changed conditions.

## 7. Run the mandatory Antibodies validator

From the Antibodies repository root, run:

```bash
.venv/bin/python tools/sanity-check.py
```

Use the environment setup documented in `documentation/sanity-check.md` if
the virtual environment or dependencies are missing.

Inspect the per-rule output, final summary, and exit status. Validation succeeds
only with exit code `0` and zero warnings. Record the command and result in the
issue or pull request. Run the validator again after any subsequent rule edit.

The validator checks the rule contract and query syntax. It does not replace
real host evidence or prove runtime matching after ingestion. Do not claim
runtime validation unless the exact query was actually executed against the
relevant parsed document using the Plum tagging engine.

Do not add an automated test suite for a detection-only YAML change. Running
the existing validator remains mandatory. Follow `AGENT.md` for tests when
parser, indexer, or tagging-engine code changes.

## 8. Submit a pull request or keep an issue open

Both sufficient real evidence and a successful Antibodies validation are
required before activating a rule or treating its implementation as complete.
A direct pull request is allowed when both requirements pass; a preliminary
issue is not required. Include the evidence and validator results in the pull
request and follow the repository's normal delivery workflow.

If evidence is missing, a required check cannot run, or validation fails:

- create an issue if none exists, or keep the existing issue open; an open issue
  is mandatory whenever proof or required validation is missing;
- explicitly state that the detection is not validated;
- describe the checks performed, their results, and the missing proof or blocker;
- do not merge or activate the proposed rule, and do not close the issue.

A draft or open pull request does not replace the required open issue. Link any
such pull request to that issue. Do not merge the unvalidated rule, close the
issue, or use an automatic closing reference while the requirements remain
unsatisfied. Keep the issue open until the evidence, validation, and requested
implementation and delivery work are complete.

If the proposed change affects an existing active rule, retain its existing
behavior while the unvalidated change remains blocked.

Passing the validator alone is not sufficient reason to close a ticket. Close
it only after the required evidence, successful validation, and requested
implementation and delivery work are complete.

## Issue or pull request update template

```text
Status: Validated / Not validated — issue remains open
Tracking issue: <required when not validated; otherwise optional>
Rule or proposed rule:
Duplicate review: <search terms, related rules/issues/PRs, and decision>
Observed endpoint and transport:
Observation date:
Requested hostname/SNI: <value or not applicable>
Sanitized evidence excerpt:
Marker and supported product identity:
Exact proposed query:
Evidence for each OR branch and combined AND conditions:
Tags and CPE: <established mapping, candidate, or not established>
Negative example: <result or not performed; optional>
Antibodies validation command:
Antibodies validation result: <exit code and warning count, or not run>
Runtime matching: <result or not performed>
Implementation and delivery status:
Remaining blockers or missing evidence:
```

Search accepts compact aliases such as `tag:cpe:a:openbsd:openssh` and normalizes them to `tag:cpe:/a:openbsd:openssh`. Always write the slash form in YAML. This applies equally to application, hardware and OS identities.
