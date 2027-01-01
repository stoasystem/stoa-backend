"""The explanation operations an agent may run: check, import, publish, withdraw (#814).

Each calls `stoa.services.explanations` under its rules - the content check,
the four languages before publishing, the conditional publish and withdrawal
against the version students read - and the operator call's own audit row
names the import or the knowledge point.
"""

from __future__ import annotations

import json
from typing import Any

from stoa.operator_calls.catalog import (
    MAX_MANIFEST_BYTES,
    ApplyExplanationImportArguments,
    DryRunExplanationImportArguments,
    GetExplanationStateArguments,
    PublishExplanationDraftsArguments,
    WithdrawExplanationArguments,
)
from stoa.operator_calls.outcome import OperatorCallRefused, Outcome
from stoa.services import explanations


_IMPORT = "explanation_import"
_UNIT = "explanation"


def _evidence(text: str) -> str:
    return text[:400]


def _refused(error: explanations.Refused, target_type: str, target_id: str) -> OperatorCallRefused:
    return OperatorCallRefused(
        error.code,
        error.message,
        target_type=target_type,
        target_id=target_id,
        evidence=_evidence(f"{error.code}: {error.message}"),
    )


def _check_size(manifest: Any, target_id: str) -> None:
    size = len(json.dumps(manifest, separators=(",", ":"), default=str).encode("utf-8"))
    if size > MAX_MANIFEST_BYTES:
        raise OperatorCallRefused(
            "manifest_too_large",
            f"The manifest is {size} bytes as JSON; one call takes at most "
            f"{MAX_MANIFEST_BYTES}. Split it into smaller manifests.",
            target_type=_IMPORT,
            target_id=target_id,
        )


def get_explanation_state(arguments: GetExplanationStateArguments) -> Outcome:
    unit_id = arguments.unitId.strip()
    answer = explanations.state(unit_id, audit_limit=arguments.auditLimit)
    if not answer["versions"] and answer["liveVersionId"] is None:
        raise OperatorCallRefused(
            "explanation_not_found",
            f"No explanation for {unit_id}.",
            target_type=_UNIT,
            target_id=unit_id,
        )
    return Outcome(answer, _UNIT, unit_id)


def dry_run_explanation_import(arguments: DryRunExplanationImportArguments) -> Outcome:
    _check_size(arguments.manifest, "")
    try:
        answer = explanations.dry_run_import(arguments.manifest)
    except explanations.Refused as error:
        raise _refused(error, _IMPORT, "") from None
    return Outcome(answer, _IMPORT, answer["importId"], _evidence(f"summary={answer['summary']}"))


def apply_explanation_import(arguments: ApplyExplanationImportArguments) -> Outcome:
    _check_size(arguments.manifest, arguments.importId)
    try:
        preview = explanations.dry_run_import(arguments.manifest)
    except explanations.Refused as error:
        raise _refused(error, _IMPORT, arguments.importId) from None
    evidence = _evidence(f"summary={preview['summary']}")
    if preview["importId"] != arguments.importId or (
        preview["confirmationCode"] != arguments.confirmationCode
    ):
        raise OperatorCallRefused(
            "confirmation_mismatch",
            "importId or confirmationCode is not the one the dry run gave for this manifest; "
            "nothing was written.",
            target_type=_IMPORT,
            target_id=arguments.importId,
            evidence=evidence,
        )
    if arguments.dryRun:
        return Outcome(preview, _IMPORT, arguments.importId, evidence)
    try:
        answer = explanations.apply_import(
            arguments.importId, arguments.confirmationCode, arguments.manifest
        )
    except explanations.Refused as error:
        raise _refused(error, _IMPORT, arguments.importId) from None
    return Outcome(answer, _IMPORT, arguments.importId, evidence)


def publish_explanation_drafts(arguments: PublishExplanationDraftsArguments) -> Outcome:
    selection: dict[str, Any] = {
        "only_unit_ids": arguments.onlyUnitIds,
        "exclude_unit_ids": arguments.excludeUnitIds,
    }
    try:
        plan = explanations.publish_plan(arguments.importId, **selection)
    except explanations.Refused as error:
        raise _refused(error, _IMPORT, arguments.importId) from None
    evidence = _evidence(
        f"publish {len(plan['toPublish'])}, blocked {len(plan['blocked'])}, "
        f"replacing {', '.join(plan['replacements']) or 'none'}"
    )
    if arguments.dryRun:
        return Outcome(plan, _IMPORT, arguments.importId, evidence)
    if arguments.confirmationCode is None:
        raise OperatorCallRefused(
            "confirmation_required",
            "Pass the confirmationCode of the dry run the person agreed to.",
            target_type=_IMPORT,
            target_id=arguments.importId,
            evidence=evidence,
        )
    try:
        answer = explanations.publish_import(
            arguments.importId,
            **selection,
            confirmation_code=arguments.confirmationCode,
            confirm_replacements=arguments.confirmReplacements,
            reason=f"{arguments.reason.strip()} (agent)".strip(),
        )
    except explanations.Refused as error:
        raise _refused(error, _IMPORT, arguments.importId) from None
    return Outcome(answer, _IMPORT, arguments.importId, evidence)


def withdraw_explanation(arguments: WithdrawExplanationArguments) -> Outcome:
    unit_id = arguments.unitId.strip()
    reason = arguments.reason.strip()
    current = explanations.state(unit_id, audit_limit=0)
    live = current["liveVersionId"]
    evidence = _evidence(f"{unit_id} {live} -> withdrawn; reason: {reason}")
    if live is None:
        raise OperatorCallRefused(
            "not_published",
            f"{unit_id} has no published explanation; there is nothing to withdraw.",
            target_type=_UNIT,
            target_id=unit_id,
            evidence=evidence,
        )
    answer: dict[str, Any] = {
        "unitId": unit_id,
        "liveVersionId": live,
        "publishedAt": current["publishedAt"],
    }
    if arguments.dryRun:
        return Outcome(answer, _UNIT, unit_id, evidence)
    if arguments.expectedPublishedVersionId is None:
        raise OperatorCallRefused(
            "expected_version_required",
            "Pass the published version the dry run showed as expectedPublishedVersionId.",
            target_type=_UNIT,
            target_id=unit_id,
            evidence=evidence,
        )
    try:
        outcome = explanations.withdraw(
            unit_id,
            expected_version_id=arguments.expectedPublishedVersionId,
            reason=f"{reason} (agent)",
        )
    except explanations.Refused as error:
        raise _refused(error, _UNIT, unit_id) from None
    return Outcome({**answer, **outcome}, _UNIT, unit_id, evidence)
