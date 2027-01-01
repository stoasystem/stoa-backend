# stoa-backend

FastAPI backend for the STOA learning platform — deployed on AWS Lambda via Mangum.

## Stack

- Python 3.12 · FastAPI · Mangum (Lambda adapter)
- AWS: Lambda (arm64) · API Gateway HTTP API · DynamoDB · S3 · Bedrock · Rekognition · SQS · SES
- Region: `eu-central-2` (Zurich)

## Setup

```bash
uv sync --extra dev
aws sso login --profile stoa
AWS_PROFILE=stoa uv run uvicorn stoa.main:app --reload   # local dev with AWS access
```

## AWS authentication

Local development and operator scripts use AWS IAM Identity Center through the `stoa` profile.
Static `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` credentials and the AWS root user are not
supported. Before live AWS work, verify the caller is account `562923011260` and an
`AWSReservedSSO_*` assumed role:

```bash
aws sso login --profile stoa
aws sts get-caller-identity --profile stoa
```

The live operator scripts default to `--profile stoa` and fail before provider access when the
caller is an IAM User, root, a non-SSO role, or the wrong AWS account.

### Admin operations for agents (`stoa-admin` MCP)

`scripts/stoa_admin_mcp.py` is a local stdio MCP server that lets Claude Code, Codex and other
agents run listed admin operations on your SSO identity, without the web console's password
(#380). Add it once, from the repository root:

```bash
claude mcp add stoa-admin -- .venv/Scripts/python scripts/stoa_admin_mcp.py
```

Log in with `aws sso login --sso-session stoa`; the server uses the profile
`AdministratorAccess-562923011260` unless `STOA_ADMIN_MCP_PROFILE` or `AWS_PROFILE` names another.
Each call invokes the `stoa-api` function's `production` alias directly, which verifies the SSO
identity with STS, runs only the operations in `src/stoa/operator_calls/catalog.py`, and records
each call in the security audit stream of `operator:agent_mcp`. Tool output never carries
activation tokens or passwords.

Read-only tools: `find_accounts`, `get_account`, and (#386) `list_teacher_applications`,
`count_review_queues`, `report_email_stats`. Tools that change data take `dryRun`, and the
agent is told to rehearse with `dryRun: true` and ask you before the real run:
`invite_account`, `reissue_invitation`, `revoke_invitation` (#384). A dry run writes nothing
but its audit row; a real run mails the same activation email the console's invitation does,
and the accounts and invitations it creates name `operator:agent_mcp` as their creator.
`send_trial_invitation` mails one address the letter inviting parents to try STOA; it opens no
account.

Parent-student links: `link_parent_student` and `unlink_parent_student` take both account numbers
and run the console's own link service. A link made here is active at once; both accounts must be
active first, so an invited one is activated before it is linked. Each answers with the student's
effective usage period before and after. Ending a link states a `reason`, and its real run needs
`expectedLinkVersion` from the dry run.

`delete_account` (#396) is irreversible. It takes a required one-sentence `reason`, and its real
run needs `confirmAccountNumber` to repeat `accountNumber`. It deletes students and parents, and
any non-admin account still invited, through the same pipeline as an account closing itself.
It refuses active teachers, administrators, accounts with an active paid subscription and
accounts already being deleted. The scheduled deletion job finishes the work within minutes, and
`get_account` shows the deletion as in progress and then completed.

Usage periods (#385): `get_usage_period` is read-only; `extend_usage_period` and
`set_usage_period` take `dryRun` and run the console's own usage-period service. A dry run shows
the end date before and after and the effective period of every student it reaches (a parent's
period reaches its current children), and writes nothing but its audit row. The real run needs
`expectedVersion` from the dry run; its period record and the account's audit event name
`operator:agent_mcp`, and the operator audit row names the record. A parent's first paid extension
needs `packageId` and mails the welcome letter (`services/family_letters.py`), here and in the
console alike.

Teacher help: `get_teacher_help_allowance` is read-only. For one student it shows this Zurich
week's teacher-help requests used and left, the weekly figure and where it comes from, when the
week starts over, and whether a request made now would be taken (with the reasons if not: the
account status, the usage period or the allowance). `set_teacher_help_allowance` sets the weekly
text answers, online classrooms or both (0 to 200; one left out stays), with a `reason`. Its real
run needs `expectedVersion` from the dry run. The package named on a paid extension does not change
these figures, so set them separately.

Curriculum (#426): `get_lesson_state`, `get_migration` and `dry_run_curriculum_migration` are
read-only. `apply_curriculum_migration` imports a manifest as drafts, which students do not see;
`publish_curriculum_drafts` puts them live, at most 60 lessons a call. `rollback_lesson` puts an
earlier version live again, `withdraw_lesson` takes a live lesson offline, and
`archive_lesson_version` retires a version that is not live. The import steps are in
`docs/knowledge-base-import.md`.

## Model-call probe

Every request to Claude goes through the model call (`src/stoa/services/model_call/`), and only its
Bedrock adapter talks to Bedrock. The tests run on an in-memory adapter that holds each body to the
rules measured against Bedrock, but only Bedrock itself has the last word on what it accepts (#430).
So a PR that changes what a model call sends (a prompt, a tool, a field of the body) is probed once,
on an SSO session, before it merges (#435, #439):

```bash
aws sso login --sso-session stoa
python scripts/probe_bedrock_token_count.py --profile <SSO profile>
```

It builds the Ask answer's request and the weekly report's request with the production code from
synthetic inputs, and sends each through the Bedrock adapter: CountTokens on the counted body, then
InvokeModelWithResponseStream on the sent body with `max_tokens` cut to 1 (well under a cent each).
It prints one `PASS` or `FAIL` line per step, with the input tokens counted, the stop reason and
usage Bedrock reported (cache write and read tokens included), or Bedrock's own error text, and
exits non-zero when anything failed. `--count-only` sends nothing and only counts: the free way to
measure what a prompt change does to the input tokens. To probe one request alone, with more
options, use `scripts/probe_ask_answer_request.py` or `scripts/probe_weekly_report_request.py`.

## Project Structure

```
src/stoa/
├── main.py          # FastAPI app + Mangum handler
├── config.py        # pydantic-settings
├── deps.py          # dependency injection
├── routers/         # API endpoints (auth, questions, students, teachers, parents, admin, files)
├── models/          # Pydantic request/response schemas
├── services/        # Business logic (AI, OCR, notify, report)
└── db/
    ├── dynamodb.py
    └── repositories/
```

## Environment Variables

See `src/stoa/config.py` for all settings. Copy `.env.example` → `.env` for local dev.
